# SPDX-License-Identifier: GPL-3.0-or-later

from PySide6 import QtWidgets
from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMainWindow, QSizeGrip, QToolButton

from spikeling_gui import navigation as NavigationButtons
from spikeling_gui.ui.generated.UI_Spikeling import Ui_Spikeling
from spikeling_gui.ui.live_translation import DesignerText
from spikeling_gui.features.electrophysiology_data_analysis.page import Spikeling103
from spikeling_gui.features.neuron_generator import page as neuron_generator
from spikeling_gui.features.stimulus_generator import page as stimulus_generator

from spikeling_gui.appearance.artwork import ARTWORK_PROPERTY, MAIN_ARTWORK
from spikeling_gui.appearance.dialogs import themed_message_box
from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.features.emulator.scope import FinishRecording
from spikeling_gui.features.extracellular.tetrode_window import TetrodeGeometryWindow
from spikeling_gui.features.settings.page import SettingsPage
from spikeling_gui.paths import resource_path
from spikeling_gui.preferences import product_name
from spikeling_gui.updates.page import GitHubPage
from spikeling_gui.version import __version__
from spikeling_gui.widgets import sliders as Sliders
from spikeling_gui.widgets import toggle_buttons as ToggleButtons
from spikeling_gui.features.tutorials.controller import TutorialController


class MainWindow(QMainWindow):
    def __init__(self):
        QMainWindow.__init__(self)
        self.ui = Ui_Spikeling()
        self.ui.setupUi(self)
        for name, filename in MAIN_ARTWORK.items():
            widget = getattr(self.ui, name, None)
            if widget is not None:
                widget.setProperty(ARTWORK_PROPERTY, filename)

        self.setWindowIcon(QIcon(str(resource_path("resources", "Spikeling.ico"))))

        self.tetrode_window = TetrodeGeometryWindow(self)

        # Remove title bar
        self.setWindowFlag(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)


        self.ui.expand_pushButton.clicked.connect(self._toggle_maximised)

        # Minimise / Restore
        self.ui.reduce_pushButton.clicked.connect(lambda: self.showMinimized())

        # Close
        self.ui.exit_pushButton.clicked.connect(lambda: self.close())

        # Create size grip to resize window
        self.sizegrip = QSizeGrip(self.ui.sizegrip)
        self._translate_window_actions()

        # Move window
        def moveWindow(event):
            # Restore before moving
            if self.isMaximized():
                self._toggle_maximised()

            # If left-clicked, move window
            if event.buttons() == Qt.LeftButton:
                self.move(self.pos() + event.globalPosition().toPoint() - self.dragPos)
                self.dragPos = event.globalPosition().toPoint()
                event.accept()

        # Custom Navigation bar movement
        self.ui.header_widget.mouseMoveEvent = moveWindow

        # Replace sliders with TickSliders
        Sliders.configure_sliders(self)

        # Put both speed sliders on the shared ladder at the same rung. Runs
        # before NavigationButtons.Buttons connects valueChanged, so seeding
        # the default cannot emit a serial write to a closed port.
        from spikeling_gui import speed_model
        speed_model.apply_speed_sliders(self.ui)


        # Generate toggle buttons
        ToggleButtons.Buttons(self)

        # Generate Navigation Buttons associated with Spikeling functions
        NavigationButtons.Buttons(self)

        # Shared offline tutorial catalogue and non-modal step guide.
        self.tutorials = TutorialController(self)

        # Theme: register every window so inline style sheets, plot canvases and
        # animated toggles are all re-themed, then expose the Settings controller.
        self.settings_page = SettingsPage(self, theme_manager)
        self._designer_text = DesignerText(self.ui)
        self._designer_text.refresh()
        self.extracellular_page.retranslate()
        self.imaging_analysis_page.retranslate()
        self.imaging_graph.retranslate()
        self.spikeling_graph.retranslate()
        self.emulator_controls.retranslate()

        theme_manager.bind(app=QApplication.instance(), main_window=self)
        theme_manager.bind(window=self.tetrode_window)
        theme_manager.repaint()

        self.github_page = GitHubPage(self)

        self.spikeling_graph.supervisor.manual_action_required.connect(
            self._show_connection_warning
        )

        from spikeling_gui.features.imaging.protein_hover import GeciHoverController

        self.geci_hover = GeciHoverController(self.ui.Imaging_GECI_comboBox, self)

        self.SerialFlag = False

        self.EmulatorConnectionFlag = False
        self.ui.StimCus_Flag = False
        self.ui.EmulatorConnectedFlag = False

        self.ImagingConnectionFlag = False

        self.MultipleImagingConnectionFlag = False

        self.ui.Exercise1_OpeningFlag = True
        self.ui.Exercise2_OpeningFlag = True
        self.ui.Exercise3_OpeningFlag = True
        self.ui.Exercise4_OpeningFlag = True
        self.ui.Exercise5_OpeningFlag = True

    # Display
        self.show()

    def _toggle_maximised(self):
        if self.isMaximized():
            self.showNormal()
            self.resize(self.width() + 1, self.height() + 1)
        else:
            self.showMaximized()

    def _translate_window_actions(self):
        self.setWindowTitle(f"{product_name()} {__version__}")
        maximise = self.tr("Restore window") if self.isMaximized() else self.tr("Maximise window")
        for widget, caption in (
            (self.ui.expand_pushButton, maximise),
            (self.ui.reduce_pushButton, self.tr("Minimise window")),
            (self.ui.exit_pushButton, self.tr("Close window")),
            (self.sizegrip, self.tr("Resize window")),
        ):
            widget.setToolTip(caption)
            widget.setAccessibleName(caption)
        scroll_actions = {
            "ScrollLeftButton": self.tr("Scroll Left"),
            "ScrollRightButton": self.tr("Scroll Right"),
        }
        for button in self.findChildren(QToolButton):
            caption = scroll_actions.get(button.objectName())
            if caption:
                button.setAccessibleName(caption)

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == QEvent.Type.WindowStateChange and hasattr(self, "sizegrip"):
            artwork = "Reduce.png" if self.isMaximized() else "Expand.png"
            theme_manager.set_widget_artwork(self.ui.expand_pushButton, artwork)
            self._translate_window_actions()
        if event.type() == QEvent.Type.LanguageChange and hasattr(self, "_designer_text"):
            self._designer_text.refresh()
            self._translate_window_actions()
            self.imaging_analysis_page.retranslate()
            self.extracellular_page.retranslate()
            self.tetrode_window.retranslate()
            NavigationButtons.configure_imaging_source_help(self)
            self.imaging_graph.retranslate()
            hover = getattr(self, "geci_hover", None)
            if hover is not None:
                hover.preview.retranslate()
            github_page = getattr(self, "github_page", None)
            if github_page is not None:
                github_page.retranslate()
            Spikeling103.Retranslate(self)
            neuron_generator.Retranslate(self)
            stimulus_generator.Retranslate(self)
            about = getattr(self, "_about_page_controller", None)
            if about is not None:
                about.retranslate()
            self.settings_page.retranslate()
            self.spikeling_graph.retranslate()
            self.emulator_controls.retranslate()
            self.tutorials.retranslate_lesson_text()

    ## GUI events
    def mousePressEvent(self, event):
        self.dragPos = event.globalPosition().toPoint()

    def _show_connection_warning(self, text: str) -> None:
        themed_message_box(
            self,
            self.tr("Spikeling not responding"),
            text,
            QtWidgets.QMessageBox.Icon.Information,
        ).exec()

    def closeEvent(self, event):
        extracellular = getattr(self, "extracellular_graph", None)
        if extracellular is not None and extracellular.session_recording.defer_close():
            event.ignore()
            return
        if extracellular is not None and not extracellular.stop_recording("Window closed"):
            event.ignore()
            themed_message_box(
                self, self.tr("Extracellular recording could not be saved"),
                self.tr("Open the Extracellular Scope and use Retry save before closing.")
                + "\n\n" + extracellular.recording_detail,
            ).exec()
            return
        imaging = getattr(self, "imaging_graph", None)
        if imaging is not None and not imaging.stop_recording("Window closed"):
            event.ignore()
            return
        if not FinishRecording(self):
            event.ignore()
            return

        graph = getattr(self, "spikeling_graph", None)

        if graph is not None:
            if not graph.stop_recording(reason="Window closed"):
                # Retain the window and its unsaved recording.
                event.ignore()
                return

        controller = getattr(self, "custom_stimulus_controller", None)
        if controller is not None and controller.running and controller.voltage:
            controller.stop()
        super().closeEvent(event)