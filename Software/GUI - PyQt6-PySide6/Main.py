# SPDX-License-Identifier: GPL-3.0-or-later

import sys
from time import perf_counter

_ENTRY_STARTED_AT = perf_counter()

if "--help" in sys.argv:
    print("Spikeling - GUI simulator while packaging with PyInstaller")
    sys.exit(0)

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.paths import resource_path
from spikeling_gui.preferences import initialise_language
from spikeling_gui.splash import SplashScreen


def create_main_window(profile=None):
    # Defer the scientific modules and generated UI until the splash is painted.
    started_at = profile.now() if profile is not None else None
    from spikeling_gui.main_window import MainWindow

    if profile is None:
        return MainWindow(defer_initialisation=True)
    profile.record("main_module_import", started_at)
    return profile.call("main_window_allocation", MainWindow,
                        defer_initialisation=True, startup_profile=profile)


if __name__ == "__main__":
    profile = None
    detailed_designer = "--profile-designer" in sys.argv
    if "--profile-startup" in sys.argv or detailed_designer:
        from spikeling_gui.startup_profile import StartupProfile

        sys.argv[:] = [arg for arg in sys.argv
                       if arg not in ("--profile-startup", "--profile-designer")]
        profile = StartupProfile(_ENTRY_STARTED_AT, detailed_designer=detailed_designer)
        profile.mark("bootstrap_imports_complete")

    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    initialise_language(app)
    theme_manager.apply(app=app)
    app.setWindowIcon(QIcon(str(resource_path("resources", "Spikeling.ico"))))

    if profile is not None:
        profile.mark("application_setup_complete")
        window = SplashScreen(lambda: create_main_window(profile), profile=profile)
    else:
        window = SplashScreen(create_main_window)
    sys.exit(app.exec())
