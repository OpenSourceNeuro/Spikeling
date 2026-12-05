# SPDX-License-Identifier: GPL-3.0-or-later

import sys
from time import perf_counter

_ENTRY_STARTED_AT = perf_counter()

# Explicit offline recovery must run before ordinary instance acquisition.
if __name__ == "__main__" and "--update-recovery" in sys.argv:
    if (not getattr(sys, "frozen", False) or sys.argv[1] != "--update-recovery"
            or "--update-worker" in sys.argv or "--update-startup" in sys.argv):
        sys.exit(1)
    from pathlib import Path
    from spikeling_gui.updates.recovery import recovery_command
    from PySide6.QtWidgets import QApplication, QMessageBox

    _recovery_app = QApplication([sys.argv[0]])
    try:
        result = recovery_command(Path(sys.executable).resolve().parent, sys.argv[2:])
    except Exception as error:
        QMessageBox.warning(None, "Spikeling recovery", str(error))
        sys.exit(1)
    QMessageBox.information(None, "Spikeling recovery", result)
    sys.exit(0)

# Internal frozen updater mode must never initialise Qt or acquisition.
if __name__ == "__main__" and "--update-worker" in sys.argv:
    from spikeling_gui.updates.worker import worker_main

    sys.exit(worker_main(sys.argv[2:]) if sys.argv[1] == "--update-worker" else 1)

_update_startup = None
if __name__ == "__main__" and "--update-startup" in sys.argv:
    from spikeling_gui.updates.health import startup_context
    from spikeling_gui.version import __version__

    try:
        if sys.argv[1] != "--update-startup":
            raise ValueError("Invalid startup invocation")
        _update_startup = startup_context(sys.argv[2:], __version__)
    except Exception:
        sys.exit(1)
    sys.argv[:] = sys.argv[:1]

if "--help" in sys.argv:
    print("Spikeling - GUI simulator while packaging with PyInstaller")
    sys.exit(0)

# Keep the lease alive until process exit, not merely until the last window
# closes: teardown may still be using installation resources.
_instance_lease = None
if __name__ == "__main__" and getattr(sys, "frozen", False):
    from pathlib import Path
    from spikeling_gui.updates.instance import acquire_gui

    try:
        _instance_lease = acquire_gui(Path(sys.executable).resolve().parent, _update_startup,
                                      archive_completed=True)
    except Exception as error:
        from PySide6.QtWidgets import QApplication, QMessageBox

        _error_app = QApplication(sys.argv)
        QMessageBox.warning(None, "Spikeling", str(error))
        sys.exit(1)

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
    if _update_startup is not None:
        from spikeling_gui.updates.health import acknowledge_startup

        def confirm_startup(main):
            # A failed acknowledgement must not force-close an active GUI.
            try:
                if main.isVisible():
                    acknowledge_startup(_update_startup)
            except Exception:
                import traceback
                traceback.print_exc()

        window._update_startup_confirmation = confirm_startup
    sys.exit(app.exec())
