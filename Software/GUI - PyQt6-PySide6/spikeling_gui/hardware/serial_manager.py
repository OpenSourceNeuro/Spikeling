"""
Serial Port Manager Module

This module provides a singleton class for managing serial port connections
across different components of the application.
"""

from PySide6.QtSerialPort import QSerialPort, QSerialPortInfo
from PySide6.QtCore import QObject, Signal, QByteArray, QMutex, QMutexLocker
from collections import deque

import struct

from .spikeling_discovery import SpikelingPort, find_port_by_serial_number

# Errors that mean "the cable/board went away"; anything else is recoverable.
FATAL_SERIAL_ERRORS = frozenset((
    QSerialPort.SerialPortError.ResourceError,
    QSerialPort.SerialPortError.DeviceNotFoundError,
    QSerialPort.SerialPortError.PermissionError,
    QSerialPort.SerialPortError.UnsupportedOperationError,
))

DEFAULT_BAUD_RATE = 500_000

# Binary sample packet from Spikeling firmware
SPIKELING_HEADER = b'\xAA\x55'
VC_SAMPLE_HEADER = b'\xAA\x56'
SPIKELING_HEADER_LEN = len(SPIKELING_HEADER)
SPIKELING_PACKET_SIZE = 16  # 8 * int16 = 16 bytes
SPIKELING_FRAME_SIZE = SPIKELING_HEADER_LEN + SPIKELING_PACKET_SIZE
V_SCALE = 100.0
I_SCALE = 100.0
SYN_V_SCALE = 100.0

class SerialPortManager(QObject):
    """
    Singleton class for managing serial port connections.

    This class ensures that only one serial port connection is active at a time
    and provides methods for opening, closing, and communicating with the port.
    It also handles asynchronous data acquisition using the readyRead signal.
    """

    # Signals
    error_occurred = Signal(str)
    connection_changed = Signal(bool)
    data_received = Signal(list)  # Eight channels for the live views.
    sample_received = Signal(list, object)  # Same channels and optional command voltage for recording.
    device_lost = Signal(str)   # emitted once when the link dies unexpectedly
    manual_action_required = Signal(str)

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SerialPortManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        super().__init__()
        self._serial_port = QSerialPort()
        # Avoid restoring stale serial settings on disconnection.
        if hasattr(self._serial_port, "setSettingsRestoredOnClose"):
            self._serial_port.setSettingsRestoredOnClose(False)
        self._port_name = ""
        self._baud_rate = DEFAULT_BAUD_RATE
        self._buffer = bytearray()
        self._data_buffer = deque(maxlen=1000)  # Buffer for storing processed data
        self._mutex = QMutex()  # Mutex for thread-safe access to the data buffer
        self._last_valid_data = None
        self._initialized = True

        # Connect the readyRead signal to the data handler
        self._serial_port.readyRead.connect(self._handle_ready_read)
        self._identity = ""                 # USB serial number of the open board
        self._serial_port.errorOccurred.connect(self._on_serial_error)

    @property
    def is_open(self):
        """Check if the serial port is open."""
        return self._serial_port.isOpen()

    @property
    def port_name(self):
        """Get the current port name."""
        return self._port_name

    def configure_port(self, port_name):
        """
        Configure the serial port, closing any existing connection first.

        Parameters
        ----------
        port_name : str
            System port name, e.g. ``"COM7"`` or ``"ttyACM0"``.

        Returns
        -------
        bool
            True when configuration succeeded.

        Notes
        -----
        The close is routed through :meth:`close` so that
        ``connection_changed(False)`` is emitted. Closing the underlying
        ``QSerialPort`` directly left observers -- including the connection
        supervisor -- believing a link was live after it had been torn down.
        """
        try:
            if self._serial_port.isOpen():
                self.close()

            self._port_name = port_name
            self._serial_port.setPortName(self._port_name)
            self._serial_port.setBaudRate(self._baud_rate)
            self._serial_port.setDataBits(QSerialPort.Data8)
            self._serial_port.setParity(QSerialPort.NoParity)
            self._serial_port.setStopBits(QSerialPort.OneStop)
            self._serial_port.setFlowControl(QSerialPort.NoFlowControl)

            return True

        except Exception as e:
            self.error_occurred.emit(f"Error configuring port: {str(e)}")
            return False

    def open(self):
        """
        Open the configured serial port with the modem lines in a known state.

        Returns
        -------
        bool
            True when the port opened successfully.

        Notes
        -----
        DTR is asserted here rather than only in :meth:`open_port`, because
        every open path must leave the line state identical. The ESP32-S3
        streams over native USB CDC: TinyUSB reports the interface connected,
        and ``USBCDC::write`` therefore emits bytes, only while the host holds
        DTR. The Linux tty layer raises it implicitly on ``open()``, so a path
        that forgets it still works there; Qt on Windows initialises the DCB
        with ``DTR_CONTROL_DISABLE``, leaving a healthy-looking handle on a
        board that transmits nothing.

        RTS is held low. On boards routing DTR/RTS to EN/IO0 through an
        auto-reset circuit, asserting both latches the chip into download
        mode, and TinyUSB inspects only DTR.
        """
        if not self._port_name:
            self.error_occurred.emit("No port selected")
            return False

        try:
            if not self._serial_port.open(QSerialPort.ReadWrite):
                error_msg = (f"Failed to open port {self._port_name}: "
                             f"{self._serial_port.errorString()}")
                self.error_occurred.emit(error_msg)
                return False

            self._serial_port.setDataTerminalReady(True)
            self._serial_port.setRequestToSend(False)
            self._serial_port.clear(QSerialPort.AllDirections)
            self._buffer.clear()

            self.connection_changed.emit(True)
            return True

        except Exception as e:
            self.error_occurred.emit(f"Error opening port: {str(e)}")
            return False

    def close(self):
        """Close the serial port."""
        if self._serial_port.isOpen():
            self._serial_port.close()
            self.connection_changed.emit(False)

    def write(self, data):
        """
        Write data to the serial port.

        Args:
            data (str): The data to write to the port

        Returns:
            bool: True if the data was successfully written, False otherwise
        """
        if not self._serial_port.isOpen():
            return False

        try:
            # Convert string to bytes and write to port
            bytes_written = self._serial_port.write(data.encode('utf-8'))
            return bytes_written > 0

        except Exception as e:
            self.error_occurred.emit(f"Error writing to port: {str(e)}")
            return False

    def _is_valid_number(self, value):
        """
        Check if a string can be converted to a float.

        Args:
            value (str): The string to check

        Returns:
            bool: True if the string can be converted to a float, False otherwise
        """
        # Check if the string is just a minus sign
        if value == '-':
            return False

        try:
            float(value)
            return True
        except ValueError:
            return False

    def _handle_ready_read(self):
        """
        Read raw binary data from the serial port and append to the buffer.
        """
        try:
            rx = self._serial_port.readAll().data()  # bytes
            if not rx:
                return

            # Accumulate bytes into our binary buffer
            self._buffer.extend(rx)

            # Process as many complete packets as we have
            self.read_and_process_data()

        except Exception as e:
            self.error_occurred.emit(f"Error processing serial data: {str(e)}")


    def get_latest_data(self):
        """
        Get the latest valid data from the buffer.

        Returns:
            list: The latest valid data, or None if no valid data is available
        """
        # First try to read directly from the serial port
        direct_data = self.read_and_process_data()
        if direct_data:
            return direct_data

        # If direct read fails, return the last valid data from the buffer
        with QMutexLocker(self._mutex):
            if self._last_valid_data:
                return self._last_valid_data.copy()
            else:
                return None

    def read_and_process_data(self):
        """
        Process the buffered binary serial data.

        Frame format on the wire:
          [0xAA][0x55][16-byte SamplePacket payload]
          [0xAA][0x56][same payload][command voltage int16, 0.01 mV]

        SamplePacket payload (little-endian int16_t):
          v_q, stim_state, Itot_q, syn1_vm_q, Isyn1_q, syn2_vm_q, Isyn2_q, trigger_q

        Emits data_received(list[float]) in this order:
          [Vm, Stim, Itot, Syn1Vm, Syn1I, Syn2Vm, Syn2I, Trigger]
        """
        try:
            last_packet = None

            while True:
                buf_len = len(self._buffer)

                # Not enough for even a header + payload
                if buf_len < SPIKELING_FRAME_SIZE:
                    break

                legacy = self._buffer.find(SPIKELING_HEADER)
                extended = self._buffer.find(VC_SAMPLE_HEADER)
                headers = [index for index in (legacy, extended) if index >= 0]
                if not headers:
                    del self._buffer[:-1]
                    break

                idx = min(headers)
                if idx:
                    del self._buffer[:idx]
                has_command = idx == extended
                frame_size = SPIKELING_FRAME_SIZE + (2 if has_command else 0)
                if len(self._buffer) < frame_size:
                    break

                payload = bytes(self._buffer[SPIKELING_HEADER_LEN:SPIKELING_FRAME_SIZE])
                command_mv = (struct.unpack_from("<h", self._buffer, SPIKELING_FRAME_SIZE)[0] / V_SCALE
                              if has_command else None)
                del self._buffer[:frame_size]

                # Unpack payload:
                v_q, stim_state_q, Itot_q, syn1_vm_q, Isyn1_q, syn2_vm_q, Isyn2_q, trigger_q = \
                    struct.unpack('<hhhhhhhh', payload)

                # Rescale:
                v = v_q / V_SCALE
                stim = float(stim_state_q)
                Itot = Itot_q / I_SCALE
                syn1_vm = syn1_vm_q / SYN_V_SCALE
                Isyn1 = Isyn1_q / I_SCALE
                syn2_vm = syn2_vm_q / SYN_V_SCALE
                Isyn2 = Isyn2_q / I_SCALE
                trigger = float(trigger_q)

                floats = [v, stim, Itot, syn1_vm, Isyn1, syn2_vm, Isyn2, trigger]

                with QMutexLocker(self._mutex):
                    self._data_buffer.append(floats)
                    self._last_valid_data = floats

                self.sample_received.emit(floats, command_mv)
                self.data_received.emit(floats)
                last_packet = floats

            return last_packet

        except Exception as e:
            self.error_occurred.emit(f"Error processing buffered data: {str(e)}")
            return None


    def get_data_buffer(self):
        """
        Get a copy of the entire data buffer.

        Returns:
            list: A copy of the data buffer
        """
        with QMutexLocker(self._mutex):
            return list(self._data_buffer)

    def clear_data_buffer(self):
        """
        Clear the data buffer.
        """
        with QMutexLocker(self._mutex):
            self._data_buffer.clear()
            self._last_valid_data = None

    def clear_buffer(self):
        """
        Clear the input buffer.
        """
        self._buffer.clear()
        self.clear_data_buffer()

    def read_all(self):
        """
        Read all available data from the serial port.

        This method is maintained for backward compatibility.
        It's recommended to use the asynchronous approach with the readyRead signal instead.

        Returns:
            bytes: The data read from the port, or None if an error occurred
        """
        if not self._serial_port.isOpen():
            return None

        try:
            return self._serial_port.readAll().data()

        except Exception as e:
            self.error_occurred.emit(f"Error reading from port: {str(e)}")
            return None

    def bytes_available(self):
        """
        Get the number of bytes available to read from the serial port.

        This method is maintained for backward compatibility.
        It's recommended to use the asynchronous approach with the readyRead signal instead.

        Returns:
            int: The number of bytes available, or 0 if the port is not open
        """
        if not self._serial_port.isOpen():
            return 0

        return self._serial_port.bytesAvailable()

    def get_serial_port(self):
        """
        Get the underlying QSerialPort object.

        Returns:
            QSerialPort: The serial port object
        """
        return self._serial_port

    # -------------------------------------------------------------------------
    # Hot-plug support
    # -------------------------------------------------------------------------
    @property
    def identity(self) -> str:
        """USB serial number of the board currently or most recently opened."""
        return self._identity

    def open_port(self, port: SpikelingPort, assert_dtr: bool = True) -> bool:
        """
        Configure and open a discovered Spikeling port in one step.

        Parameters
        ----------
        port : SpikelingPort
            Descriptor returned by :func:`spikeling_discovery.discover_spikeling_ports`.
        assert_dtr : bool, optional
            Raise DTR/RTS after opening. The ESP32-S3 native USB CDC does not
            reset on DTR, so asserting it is safe and keeps external USB-UART
            bridges from floating; set ``False`` for bridges wired to EN/BOOT.

        Returns
        -------
        bool
            ``True`` when the port is open and the input buffers are clean.
        """
        if not self.configure_port(port.port_name):
            return False
        if not self.open():
            return False

        self._identity = port.serial_number
        self._serial_port.setDataTerminalReady(assert_dtr)
        self._serial_port.setRequestToSend(False)
        self._serial_port.clear(QSerialPort.AllDirections)
        self.clear_buffer()
        return True

    def is_device_still_present(self) -> bool:
        """Check the active USB identity, or the COM node if none is exposed."""
        if self._identity:
            return find_port_by_serial_number(self._identity) is not None
        return any(info.portName() == self._port_name
                   for info in QSerialPortInfo.availablePorts())

    def _on_serial_error(self, error) -> None:
        """
        Close the link and announce the loss when the OS reports a fatal error.

        ``QSerialPort`` keeps reporting :class:`ResourceError` until the port is
        closed, so the port is torn down here rather than left half-open.
        """
        if error == QSerialPort.SerialPortError.NoError:
            return
        if error not in FATAL_SERIAL_ERRORS:
            self.error_occurred.emit(f"Serial error: {self._serial_port.errorString()}")
            return

        message = self._serial_port.errorString() or "Device removed"
        self._serial_port.clearError()
        was_open = self._serial_port.isOpen()
        self.close()
        if was_open:
            self.device_lost.emit(message)


# Create a global instance of the serial port manager
serial_manager = SerialPortManager()
