"""
Serial Port Manager Module

This module provides a singleton class for managing serial port connections
across different components of the application.
"""

from PySide6.QtSerialPort import QSerialPort, QSerialPortInfo
from PySide6.QtCore import QObject, Signal, QByteArray, QMutex, QMutexLocker
from collections import deque

import struct
import math

from .acquisition_diagnostics import (HEADER as DIAGNOSTIC_HEADER,
                                     FRAME_SIZE as DIAGNOSTIC_SIZE, decode_frame)

from .spikeling_discovery import (
    GENERIC_USB_UART_VENDOR_IDS, SpikelingPort, find_port_by_serial_number,
)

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
INDICATOR_STATUS_HEADER = b'\xAA\x57'
INDICATOR_STATUS_SIZE = 6


def indicator_status_crc(data):
    """CRC-8/ATM, matching firmware: polynomial 0x07, initial value zero."""
    crc = 0
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = ((crc << 1) ^ (0x07 if crc & 0x80 else 0)) & 0xFF
    return crc


def decode_indicator_status(frame):
    """Return (request_id, LED enabled, buzzer enabled), or None."""
    if (len(frame) != INDICATOR_STATUS_SIZE or frame[:2] != INDICATOR_STATUS_HEADER
            or frame[2] != 1 or frame[4] & 0xFC
            or indicator_status_crc(frame[2:5]) != frame[5]):
        return None
    return frame[3], bool(frame[4] & 1), bool(frame[4] & 2)


SPIKELING_HEADER_LEN = len(SPIKELING_HEADER)
SPIKELING_PACKET_SIZE = 16  # 8 * int16 = 16 bytes
SPIKELING_FRAME_SIZE = SPIKELING_HEADER_LEN + SPIKELING_PACKET_SIZE
V_SCALE = 100.0
I_SCALE = 100.0
SYN_V_SCALE = 100.0

OWNERSHIP_STATUS_HEADER = b'\xAA\x58'
OWNERSHIP_STATUS_SIZE = 8
OWNERSHIP_FIELDS = ('noise', 'photo_gain', 'photo_decay', 'photo_recovery', 'syn1_gain', 'syn1_decay', 'syn2_gain', 'syn2_decay', 'stim_strength', 'stim_frequency', 'cc_patch', 'vc_hold')
DEFAULT_OWNERSHIP_FIELDS = frozenset(("photo_decay", "photo_recovery", "syn1_decay", "syn2_decay"))


def decode_ownership_status(frame):
    """Return (request ID, host mask, context), or None for an invalid frame."""
    if (len(frame) != OWNERSHIP_STATUS_SIZE or frame[:2] != OWNERSHIP_STATUS_HEADER
            or frame[2] != 1 or frame[5] & 0xF0 or frame[6] & 0xE0
            or ((frame[6] >> 3) & 3) == 3
            or indicator_status_crc(frame[2:7]) != frame[7]):
        return None
    return frame[3], frame[4] | (frame[5] << 8), frame[6]


def describe_ownership(mask, context):
    """Decode the retained configuration; no controls are changed here."""
    state = {name: ("host" if mask & (1 << index) else
                    "default" if name in DEFAULT_OWNERSHIP_FIELDS else "physical")
             for index, name in enumerate(OWNERSHIP_FIELDS)}
    state.update(clamp="VC" if context & 1 else "CC",
                 stimulus="custom" if context & 2 else "built-in",
                 vc_backend="active" if context & 4 else "passive",
                 vc_pathway=("holding+input", "direct", "step")[(context >> 3) & 3])
    return state


PHARM_STATUS_HEADER = b"\xAA\x59"
PHARM_STATUS_SIZE = 11


def decode_pharm_status(frame):
    """Decode AA59 PHS v1 payload; legacy AA56 is always a VC sample here."""
    if (len(frame) != PHARM_STATUS_SIZE or frame[:2] != PHARM_STATUS_HEADER
            or frame[2] != 1 or frame[3] > 2 or frame[4] > 2):
        return None
    checksum = 0
    for byte in frame[2:10]:
        checksum ^= byte
    if checksum != frame[10]:
        return None
    gain1, gain2 = struct.unpack_from("<hh", frame, 6)
    return frame[3], frame[4], frame[5], gain1 / 100.0, gain2 / 100.0


NUMERICAL_HEADERS = (b"\xAA\x5A", b"\xAA\x5B")
NUMERICAL_SIZES = (41, 55)
NUMERICAL_FIELDS = (('noise_sigma', 'noise_gui_amp', 'photo_gain', 'photo_decay', 'photo_recovery', 'syn1_gain', 'syn1_decay', 'syn2_gain', 'syn2_decay'), ('stim_strength_analog', 'stim_strength_digital', 'stim_period_modifier', 'cc_patch_current', 'vc_hold_mV', 'vc_span_mV', 'a', 'b', 'c', 'd', 'v_rest', 'step_us', 'model_id'))


def decode_numerical_status(frame):
    """Return request, group, independent snapshot; reject invalid records."""
    group = next((i for i, header in enumerate(NUMERICAL_HEADERS) if frame[:2] == header), None)
    if (group is None or len(frame) != NUMERICAL_SIZES[group] or frame[2] != 1
            or indicator_status_crc(frame[2:-1]) != frame[-1]):
        return None
    values = struct.unpack_from("<9f" if group == 0 else "<11fIh", frame, 4)
    if not all(math.isfinite(value) for value in values):
        return None
    if group == 1 and (values[-2] == 0 or not -1 <= values[-1] < 20):
        return None
    return frame[3], group, dict(zip(NUMERICAL_FIELDS[group], values))


class SerialPortManager(QObject):
    """
    Singleton class for managing serial port connections.

    This class ensures that only one serial port connection is active at a time
    and provides methods for opening, closing, and communicating with the port.
    It also handles asynchronous data acquisition using the readyRead signal.
    """

    # Signals
    error_occurred = Signal(str)
    command_stream_fault = Signal(str)
    connection_changed = Signal(bool)
    acquisition_diagnostics_received = Signal(object)  # CRC-validated snapshot
    numerical_status_received = Signal(int, int, object)  # request, group, values
    pharm_status_received = Signal(int, int, int, float, float)  # receptors, flags, gains
    ownership_status_received = Signal(int, int, int)  # request, host mask, context
    indicator_status_received = Signal(int, bool, bool)  # request ID, LED enabled, buzzer enabled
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
        self.control_write_revision = 0
        self.operating_context_revision = 0
        self.scientific_candidates_rejected = 0
        self.noise_amplitude_known = False
        self.command_stream_uncertain = False
        self._command_write_in_progress = False
        self._closing_port = False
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

    def open(self, assert_dtr: bool = True):
        """
        Open the configured serial port with the modem lines in a known state.

        Returns
        -------
        bool
            True when the port opened successfully.

        Notes
        -----
        Native USB requires DTR for streaming; a USB-UART bridge may use
        DTR and RTS to drive the ESP32 boot/reset circuit. On Spikeling V2,
        GPIO0 is also the first MCP3208 chip select. Do not assert DTR on
        the bridge, even temporarily as part of open_port(). The discovery
        path supplies the transport-specific policy; the default preserves
        native-USB compatibility for direct callers.
        """
        if getattr(self, "command_stream_uncertain", False):
            self.error_occurred.emit("Serial command stream is locked; board reset required.")
            return False

        if not self._port_name:
            self.error_occurred.emit("No port selected")
            return False

        try:
            if not self._serial_port.open(QSerialPort.ReadWrite):
                error_msg = (f"Failed to open port {self._port_name}: "
                             f"{self._serial_port.errorString()}")
                self.error_occurred.emit(error_msg)
                return False

            self._serial_port.setRequestToSend(False)
            self._serial_port.setDataTerminalReady(assert_dtr)
            self._serial_port.clear(QSerialPort.AllDirections)
            self._buffer.clear()

            self.control_write_revision += 1
            self.operating_context_revision = (
                getattr(self, "operating_context_revision", 0) + 1
            )
            self.noise_amplitude_known = False
            self.connection_changed.emit(True)
            return True

        except Exception as e:
            self.error_occurred.emit(f"Error opening port: {str(e)}")
            return False

    def _outbound_transmission_uncertain(self):
        """Check evidence of commands that may not be fully transmitted."""
        if getattr(self, "_command_write_in_progress", False):
            return True

        try:
            pending = self._serial_port.bytesToWrite()
        except Exception:
            return True

        # An unknown queue state is not evidence of an empty queue.
        return type(pending) is not int or pending != 0

    def close(self):
        """Close the port without ignoring pending outbound commands."""
        if getattr(self, "_closing_port", False):
            return

        if not self._serial_port.isOpen():
            return

        self._closing_port = True

        try:
            if (
                not getattr(self, "command_stream_uncertain", False)
                and SerialPortManager._outbound_transmission_uncertain(self)
            ):
                self._mark_command_stream_uncertain(
                    "Serial port closed with uncertain outbound commands; "
                    "board reset required."
                )

            self._serial_port.close()
        finally:
            self._closing_port = False

        self.connection_changed.emit(False)

    def _mark_command_stream_uncertain(self, reason):
        """Latch an uncertain command stream before notifying observers.

        Reopening the host port does not prove that the firmware parser
        has discarded a previously transmitted command fragment.
        """
        if getattr(self, "command_stream_uncertain", False):
            return

        self.command_stream_uncertain = True
        self.control_write_revision += 1
        self.operating_context_revision = (
            getattr(self, "operating_context_revision", 0) + 1
        )
        self.noise_amplitude_known = False

        self.command_stream_fault.emit(reason)
        self.error_occurred.emit(reason)

    def acknowledge_board_reset(self):
        """Clear the fault only after explicit operator confirmation.

        The current protocol cannot independently verify a board reset.
        This must never be called by ordinary reconnect logic.
        """
        if self._serial_port.isOpen():
            return False

        if not self.command_stream_uncertain:
            return False

        self.control_write_revision += 1
        self.operating_context_revision = (
            getattr(self, "operating_context_revision", 0) + 1
        )
        self.noise_amplitude_known = False
        self.command_stream_uncertain = False
        return True

    def write(self, data):
        """Return True only for complete host-side command enqueueing.

        Complete enqueueing is not confirmation of firmware execution.
        Never replay a command after uncertain partial transmission.
        """
        if getattr(self, "command_stream_uncertain", False):
            return False

        if not self._serial_port.isOpen():
            return False

        if not isinstance(data, str) or not data.strip():
            return False

        # Do not allow an unterminated command to contaminate the
        # next transaction in the firmware's persistent line parser.
        if not data.endswith("\n"):
            self.error_occurred.emit(
                "Serial command rejected: missing newline terminator."
            )
            return False

        if getattr(self, "_command_write_in_progress", False):
            return False

        try:
            tokens = data.split()
            read_only = (len(data.splitlines()) == 1 and (
                (len(tokens) == 2 and tokens[0] in
                 ("BST", "BOW", "PHS2", "BDG"))
                or (len(tokens) == 3 and tokens[0] == "BNV")))

            # Waveform values do not change the monitored operating
            # context. Preserve the existing general control revision.
            waveform_only = (
                len(data.splitlines()) == 1
                and data.endswith("\n")
                and (
                    (len(tokens) == 2
                     and tokens[0] in ("SC1", "VCMD"))
                    or tokens == ["TR"]
                )
            )

            if not read_only:
                self.control_write_revision += 1

                if not waveform_only:
                    self.operating_context_revision = (
                        getattr(self, "operating_context_revision", 0) + 1
                    )

                if any(token in ("NO0", "NO1", "NOA") for token in tokens):
                    self.noise_amplitude_known = False

            encoded = data.encode("utf-8")

        except Exception as error:
            self.error_occurred.emit(
                f"Error preparing serial command: {error}"
            )
            return False

        self._command_write_in_progress = True

        try:
            bytes_written = self._serial_port.write(encoded)

        except Exception as error:
            self._mark_command_stream_uncertain(
                f"Serial command transmission uncertain: {error}"
            )
            return False

        finally:
            self._command_write_in_progress = False

        if bytes_written != len(encoded):
            if bytes_written == 0:
                self.error_occurred.emit(
                    "Serial command was not accepted."
                )
            else:
                self._mark_command_stream_uncertain(
                    "Incomplete serial command acceptance "
                    f"({bytes_written}/{len(encoded)} bytes); "
                    "board reset required."
                )
            return False

        if getattr(self, "command_stream_uncertain", False):
            return False

        if not self._serial_port.isOpen():
            return False

        if (len(data.splitlines()) == 1
                and len(tokens) == 2
                and tokens[0] == "NOA"):
            try:
                amplitude = float(tokens[1])
                self.noise_amplitude_known = (
                    math.isfinite(amplitude) and 0 <= amplitude <= 100
                )
            except ValueError:
                pass

        return True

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
          [0xAA][0x57][version][request ID][enable flags][CRC-8]
          [0xAA][0x58][version][request ID][host mask LE16][context][CRC-8]
          [0xAA][0x59][PHS version][receptor IDs][flags][two signed gains][XOR]

        SamplePacket payload (little-endian int16_t):
          v_q, stim_state, Itot_q, syn1_vm_q, Isyn1_q, syn2_vm_q, Isyn2_q, trigger_q

        Emits data_received(list[float]) in this order:
          [Vm, Stim, Itot, Syn1Vm, Syn1I, Syn2Vm, Syn2I, Trigger]
        """
        try:
            last_packet = None
            rejected_candidates = 0

            while True:
                if getattr(self, "command_stream_uncertain", False):
                    # Do not publish additional scientific or status
                    # frames while queued fault teardown is pending.
                    self._buffer.clear()
                    break

                buf_len = len(self._buffer)

                # A status frame is shorter than either scientific sample.
                if buf_len < 2:
                    break

                legacy = self._buffer.find(SPIKELING_HEADER)
                extended = self._buffer.find(VC_SAMPLE_HEADER)
                status = self._buffer.find(INDICATOR_STATUS_HEADER)
                ownership = self._buffer.find(OWNERSHIP_STATUS_HEADER)
                pharm = self._buffer.find(PHARM_STATUS_HEADER)
                numerical0 = self._buffer.find(NUMERICAL_HEADERS[0])
                numerical1 = self._buffer.find(NUMERICAL_HEADERS[1])
                diagnostic = self._buffer.find(DIAGNOSTIC_HEADER)
                headers = [index for index in (legacy, extended, status, ownership, pharm, numerical0, numerical1, diagnostic) if index >= 0]
                if not headers:
                    del self._buffer[:-1]
                    break

                idx = min(headers)
                if idx:
                    del self._buffer[:idx]
                if idx == diagnostic:
                    if len(self._buffer) < DIAGNOSTIC_SIZE:
                        break
                    snapshot = decode_frame(bytes(self._buffer[:DIAGNOSTIC_SIZE]))
                    if snapshot is None:
                        del self._buffer[0]
                        continue
                    del self._buffer[:DIAGNOSTIC_SIZE]
                    self.acquisition_diagnostics_received.emit(snapshot)
                    continue
                if idx in (numerical0, numerical1):
                    group = 0 if idx == numerical0 else 1
                    size = NUMERICAL_SIZES[group]
                    if len(self._buffer) < size:
                        break
                    report = decode_numerical_status(bytes(self._buffer[:size]))
                    if report is None:
                        del self._buffer[0]
                        continue
                    del self._buffer[:size]
                    self.numerical_status_received.emit(*report)
                    continue
                if idx == pharm:
                    if len(self._buffer) < PHARM_STATUS_SIZE:
                        break
                    report = decode_pharm_status(bytes(self._buffer[:PHARM_STATUS_SIZE]))
                    if report is None:
                        del self._buffer[0]
                        continue
                    del self._buffer[:PHARM_STATUS_SIZE]
                    self.pharm_status_received.emit(*report)
                    continue
                if idx == ownership:
                    if len(self._buffer) < OWNERSHIP_STATUS_SIZE:
                        break
                    report = decode_ownership_status(bytes(self._buffer[:OWNERSHIP_STATUS_SIZE]))
                    if report is None:
                        del self._buffer[0]
                        continue
                    del self._buffer[:OWNERSHIP_STATUS_SIZE]
                    self.ownership_status_received.emit(*report)
                    continue
                if idx == status:
                    if len(self._buffer) < INDICATOR_STATUS_SIZE:
                        break
                    report = decode_indicator_status(bytes(self._buffer[:INDICATOR_STATUS_SIZE]))
                    if report is None:
                        # Resynchronise rather than swallowing a following sample.
                        del self._buffer[0]
                        continue
                    del self._buffer[:INDICATOR_STATUS_SIZE]
                    self.indicator_status_received.emit(*report)
                    continue
                has_command = idx == extended
                frame_size = SPIKELING_FRAME_SIZE + (2 if has_command else 0)
                if len(self._buffer) < frame_size:
                    break

                payload = bytes(self._buffer[SPIKELING_HEADER_LEN:SPIKELING_FRAME_SIZE])
                command_mv = (struct.unpack_from("<h", self._buffer, SPIKELING_FRAME_SIZE)[0] / V_SCALE
                              if has_command else None)
                # Unpack before consuming the presumed frame.
                v_q, stim_state_q, Itot_q, syn1_vm_q, Isyn1_q, syn2_vm_q, Isyn2_q, trigger_q = \
                    struct.unpack('<hhhhhhhh', payload)

                # All maintained scientific wire formats define the
                # trigger as a binary stimulus marker. Other int16
                # fields retain their complete representable ranges.
                if trigger_q not in (0, 1):
                    self.scientific_candidates_rejected = (
                        getattr(self, "scientific_candidates_rejected", 0) + 1
                    )
                    rejected_candidates += 1

                    # A truncated frame may overlap the following
                    # valid header. Search again rather than consuming
                    # the complete presumed frame.
                    del self._buffer[0]
                    continue

                del self._buffer[:frame_size]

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

            if rejected_candidates:
                self.error_occurred.emit(
                    f"Rejected {rejected_candidates} scientific frame "
                    "candidate(s): invalid binary trigger."
                )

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

    def open_port(self, port: SpikelingPort, assert_dtr: bool | None = None) -> bool:
        """
        Configure and open a discovered Spikeling port in one step.

        Parameters
        ----------
        port : SpikelingPort
            Descriptor returned by :func:`spikeling_discovery.discover_spikeling_ports`.
        assert_dtr : bool or None, optional
            By default leave DTR deasserted for known USB-UART bridges
            (CP210x, CH34x, FTDI, PL2303) and generic bridge candidates.
            Retain DTR assertion for native USB candidates. An explicit
            value overrides this policy. RTS remains deasserted.

        Returns
        -------
        bool
            ``True`` when the port is open and the input buffers are clean.
        """
        if assert_dtr is None:
            assert_dtr = not (
                port.vendor_id in GENERIC_USB_UART_VENDOR_IDS or port.confidence == 0
            )
        if not self.configure_port(port.port_name):
            return False
        if not self.open(assert_dtr=assert_dtr):
            return False

        self._identity = port.serial_number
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

        if error == QSerialPort.SerialPortError.WriteError:
            self._mark_command_stream_uncertain(
                "Asynchronous serial write error; board reset required: "
                + self._serial_port.errorString()
            )
            return

        if getattr(self, "_closing_port", False):
            return

        if error not in FATAL_SERIAL_ERRORS:
            self.error_occurred.emit(f"Serial error: {self._serial_port.errorString()}")
            return

        message = self._serial_port.errorString() or "Device removed"

        if getattr(self, "command_stream_uncertain", False):
            return

        if SerialPortManager._outbound_transmission_uncertain(self):
            self._mark_command_stream_uncertain(
                "Serial connection lost with uncertain outbound commands; "
                "board reset required: " + message
            )
            # The queued supervisor fault handler owns teardown.
            return

        self._serial_port.clearError()
        was_open = self._serial_port.isOpen()
        self.close()
        if was_open:
            self.device_lost.emit(message)


# Create a global instance of the serial port manager
serial_manager = SerialPortManager()
