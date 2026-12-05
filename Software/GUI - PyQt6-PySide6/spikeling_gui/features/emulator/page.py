
########################################################################
#                          Libraries import                            #

from PySide6.QtCore import QCoreApplication, QSize

from spikeling_gui.widgets.recording import prepare_recording, style_recording_button

from spikeling_gui.appearance.dialogs import show_popup
from spikeling_gui.appearance.palette import DarkSolarized
from spikeling_gui.widgets import menu_animation

from . import scope




class Emulator():

    def ShowPage(self):
        self.ui.Emulator_rightMenuContainer.setMinimumSize(QSize(menu_animation.spikerightMenu_max, 16777215))
        self.ui.mainbody_stackedWidget.setCurrentWidget(self.ui.page_Spikeling_NeuronEmulator)
        self.ui.Emulator_Oscilloscope_widget.setBackground(DarkSolarized[0])
        self.ui.Emulator_CustomStimulus_display.setBackground(DarkSolarized[0])
        menu_animation.toggleMenu(self, self.ui.Emulator_rightMenuContainer, menu_animation.spikerightMenu_min, menu_animation.spikerightMenu_max, menu_animation.animation_speed,
                                     self.ui.Emulator_rightMenuSubContainer_pushButton, self.icon_SpikelingMenuRight, self.icon_SpikelingDropMenuRight, True)



    # Data Recording Functions
    def RecordButton(self):
        button = self.ui.Emulator_DataRecording_Record_pushButton
        if getattr(self, "_emulator_save_pending", False):
            path = prepare_recording(self, self.ui.Emulator_DataRecording_File_lineEdit.text(), (".metadata.json",))
            if path is None or not getattr(self, "_emulator_save_pending", False) or self.recordflag:
                button.setChecked(self.recordflag)
                style_recording_button(button, False)
                return
            self._emulator_recording_destination = path
            self.Emulator_RecordingPath = path.path
            scope.FinishRecording(self)
            return
        if not button.isChecked():
            scope.FinishRecording(self)
            return
        if not getattr(self.ui, "EmulatorConnectedFlag", False):
            button.setChecked(False)
            title = QCoreApplication.translate("Emulator", "Emulator stopped")
            message = QCoreApplication.translate("Emulator", "Start the Spikeling emulator before recording.")
            show_popup(self, title, message)
            return
        filename = self.ui.Emulator_DataRecording_File_lineEdit
        path = prepare_recording(self, filename.text(), (".metadata.json",))
        if path is None:
            button.setChecked(False)
            return
        if self.recordflag or getattr(self, "_emulator_save_pending", False):
            button.setChecked(self.recordflag)
            return
        if not getattr(self.ui, "EmulatorConnectedFlag", False):
            button.setChecked(False)
            return
        self._emulator_recording_destination = path
        self.ui.Emulator_recording_path = path.path
        style_recording_button(button, True)
        filename.setEnabled(False)
        self.ui.Emulator_DataRecording_Folder_pushButton.setEnabled(False)
        scope.UpdateRecordingState(self)
