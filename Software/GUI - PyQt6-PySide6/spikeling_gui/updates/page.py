"""
GitHub page: version information and in-place application updates.

Shows the running version alongside the newest published release, and offers
a one-click download-and-install path that picks the archive matching the
host platform.

The page layout and static text live in UI_Spikeling.ui. This controller
binds the Designer widgets to the release service and the project links.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from PySide6.QtCore import QTimer, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QApplication, QMessageBox

from spikeling_gui.appearance.dialogs import themed_message_box
from spikeling_gui.appearance.theme_manager import theme_manager
from .i18n import Message, tr
from .installer import (
    InstallError, can_install, cleanup_staging,
    new_download_directory, prepare_verified_update,
)
from .service import ReleaseInfo, UpdateService, UpdateStage, host_platform_key, install_root, is_frozen
from .transaction import TransactionError, inspect_transaction
from .qualification import Handoff, installation_enabled
from .worker import launch_worker
from spikeling_gui.version import __version__, ISSUES_URL, RELEASES_URL, REPOSITORY_URL


DOCUMENTATION_URL = "https://opensourceneuro.github.io/Spikeling/"
PROJECT_PAPER_URL = "https://doi.org/10.1371/journal.pbio.2006760"

PLATFORM_LABELS = {"Windows": "Windows", "Darwin": "macOS", "Linux": "Linux"}


class GitHubPage:
    """
    Controller for the GitHub / updates page.

    Parameters
    ----------
    parent : PySide6.QtWidgets.QMainWindow
        Main window owning ``self.ui``.
    service : update_service.UpdateService, optional
        Release client; a dedicated instance is created when omitted.
    """

    def __init__(self, parent, service: Optional[UpdateService] = None) -> None:
        self.parent = parent
        self.ui = parent.ui
        self.service = service or UpdateService(parent=parent)

        self._latest: Optional[ReleaseInfo] = None
        self._status: Message | str | Exception | None = None
        self._status_detail: Message | str | None = None
        self._latest_caption: Message | str | None = None
        self._notes_missing = False
        self._progress_bytes = None
        self._archive: Optional[Path] = None
        self._checked_once = False
        self._installing = False
        self._requested_release = None
        self._handoff = None
        self._handoff_timer = QTimer(parent)
        self._handoff_timer.setInterval(100)
        self._handoff_timer.timeout.connect(self._poll_handoff)

        self._bind_controls()

        self.service.checkFinished.connect(self._on_check_finished)
        self.service.checkFailed.connect(self._on_check_failed)
        self.service.downloadProgress.connect(self._on_progress)
        self.service.downloadFinished.connect(self._on_download_finished)
        self.service.downloadFailed.connect(self._on_download_failed)
        self.service.stageChanged.connect(self._on_stage_changed)

        # Startup must not remove a workspace that a detached helper may own.
        # Recovery-aware cleanup will be introduced with the transaction journal.
        cleanup_staging()

    # ------------------------------------------------------------------
    # Page selection
    # ------------------------------------------------------------------

    def ShowPage(self) -> None:
        """
        Display the page, checking for updates on the first visit.

        The check is deferred to first display rather than run at start-up:
        it must not add a network round trip to the launch path, and a user
        who never opens this page never contacts GitHub.
        """
        self.ui.mainbody_stackedWidget.setCurrentWidget(self.ui.page_GitHub)
        if not self._checked_once:
            self._checked_once = True
            self.CheckForUpdates()

    # ------------------------------------------------------------------
    # Designer bindings
    # ------------------------------------------------------------------

    def _bind_controls(self) -> None:
        ui = self.ui
        self._latest_label = ui.GitHub_LatestValue_label
        self._status_label = ui.GitHub_Status_label
        self._notes = ui.GitHub_Notes_textBrowser
        self._progress = ui.GitHub_Download_progressBar
        self._check_button = ui.GitHub_Check_pushButton
        self._install_button = ui.GitHub_Install_pushButton
        self._prerelease_box = ui.GitHub_Prereleases_checkBox

        ui.GitHub_InstalledValue_label.setText(__version__)
        location = str(install_root())
        ui.GitHub_InstallPathValue_label.setText(location)
        ui.GitHub_InstallPathValue_label.setToolTip(location)
        self.retranslate()
        self._progress.hide()

        self._check_button.clicked.connect(self.CheckForUpdates)
        self._install_button.clicked.connect(self.InstallUpdate)
        self._prerelease_box.toggled.connect(lambda _: self.CheckForUpdates())
        ui.GitHub_OpenRelease_pushButton.clicked.connect(
            lambda: self._open(self._latest.url if self._latest and self._latest.url
                               else RELEASES_URL))

        links = (
            (ui.GitHub_Repository_pushButton, REPOSITORY_URL),
            (ui.GitHub_Documentation_pushButton, DOCUMENTATION_URL),
            (ui.GitHub_Issues_pushButton, ISSUES_URL),
            (ui.GitHub_Contribute_pushButton, f"{REPOSITORY_URL}#contributing"),
        )
        for button, url in links:
            button.clicked.connect(lambda checked=False, target=url: self._open(target))

    def retranslate(self):
        ui = self.ui
        platform = host_platform_key()
        name = PLATFORM_LABELS.get(platform, platform)
        ui.GitHub_PlatformValue_label.setText(
            name if is_frozen() else tr("{platform} (running from source)", platform=name))
        if self._status is not None:
            self._refresh_status_text()
        if self._latest_caption is not None:
            self._latest_label.setText(str(self._latest_caption))
        if self._notes_missing:
            self._notes.setMarkdown(tr("_No release notes provided._"))
        self._refresh_progress_format()
        tabs = ui.GitHub_tabWidget
        tabs.setTabToolTip(tabs.indexOf(ui.GitHub_Updates_tab), tr(
            "Check desktop GUI versions, read release notes and access available updates."))
        tabs.setTabToolTip(tabs.indexOf(ui.GitHub_Project_tab), tr(
            "Find source files, documentation, issue reporting and contribution guidance."))

    @staticmethod
    def _open(url: str) -> None:
        """Open a URL in the system browser."""
        QDesktopServices.openUrl(QUrl(url))

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------

    def CheckForUpdates(self) -> None:
        """Query GitHub for the newest release."""
        if self._installing or self.service.busy:
            return
        self._set_status(Message("Checking github.com for new releases..."))
        self._install_button.setEnabled(False)
        self.service.check_for_updates(
            include_prereleases=self._prerelease_box.isChecked())

    def _installation_permission(self, release):
        permitted, reason = can_install()
        if not permitted:
            return permitted, reason
        if release.checksums is None:
            return False, Message("No checksum manifest is published. Install this release manually.")
        recovery = inspect_transaction(install_root())
        if recovery.state != "NONE":
            return False, Message("An update recovery workspace exists ({state}). Automatic installation is disabled.",
                                  state=recovery.state)
        if not installation_enabled(install_root(), release):
            return False, Message("Automatic installation is temporarily disabled. Install releases manually.")
        if not release.is_newer_than_running:
            return False, Message("Only a newer release may be installed.")
        return True, None

    def InstallUpdate(self) -> None:
        """Confirm, then download the archive for this platform."""
        if self._latest is None or self._latest.asset is None:
            return

        if self._installing or self.service.busy:
            return
        permitted, reason = self._installation_permission(self._latest)
        if not permitted:
            themed_message_box(
                self.parent, tr("Cannot install automatically"),
                str(reason) + "\n\n" + tr(
                    "The release page will open so the archive can be installed manually."
                ),
                QMessageBox.Icon.Information,
            ).exec()
            self._open(self._latest.url or RELEASES_URL)
            return

        size_mb = self._latest.asset.size / (1024 * 1024)
        box = themed_message_box(
            self.parent, tr("Install update"),
            tr(
                "Download {archive} ({size:.1f} MB) and install it in {folder}?\n\n"
                "Spikeling will close and reopen automatically. Recordings, neuron models "
                "and stimuli already on disk are preserved.\n\n"
                "Stop any running acquisition before continuing.",
                archive=self._latest.asset.name, size=size_mb, folder=install_root(),
            ),
            QMessageBox.Icon.Question,
        )
        box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        box.setDefaultButton(QMessageBox.StandardButton.No)

        self._requested_release = self._latest
        self._installing = True
        self._on_stage_changed(self.service.stage)
        if box.exec() != QMessageBox.StandardButton.Yes.value:
            self._finish_install_attempt()
            return

        try:
            permitted, reason = self._installation_permission(self._requested_release)
            if not permitted:
                raise InstallError(reason)
            destination = new_download_directory()
        except (InstallError, OSError) as error:
            self._finish_install_attempt()
            self._set_status(Message("Installation could not be prepared: {error}", error=error), bad=True)
            return

        self._progress.setVisible(True)
        self._progress.setValue(0)
        self._progress_bytes = None
        self._refresh_progress_format()
        self._set_status(Message("Downloading {archive}...", archive=self._latest.asset.name))
        self.service.download(self._requested_release, destination)

    # ------------------------------------------------------------------
    # Service callbacks
    # ------------------------------------------------------------------

    def _on_check_finished(self, release: Optional[ReleaseInfo]) -> None:
        """Present the newest release, or report that none was found."""
        self._latest = release

        if release is None:
            self._set_latest_caption(Message("None found"))
            self._set_status(Message("No published release matched the current filter."))
            return

        caption = Message("{release} (pre-release)", release=release.tag) if release.prerelease else release.tag
        self._set_latest_caption(caption)
        self._notes_missing = not release.notes
        self._notes.setMarkdown(release.notes or tr("_No release notes provided._"))

        if not release.is_newer_than_running:
            self._install_button.setEnabled(False)
            self._set_status(Message("Spikeling {version} is up to date.", version=__version__), good=True)
            return

        if release.asset is None:
            self._install_button.setEnabled(False)
            platform = host_platform_key()
            self._set_status(Message(
                "{release} is available but publishes no {platform} build. Open the release page to check manually.",
                release=release.tag, platform=PLATFORM_LABELS.get(platform, platform),
            ))
            return

        permitted, reason = self._installation_permission(release)
        self._install_button.setEnabled(permitted)
        available = Message("{release} is available ({archive}, {size:.1f} MB).", release=release.tag,
                            archive=release.asset.name, size=release.asset.size / (1024 * 1024))
        self._set_status(available, attention=True, detail=reason)

    def _set_latest_caption(self, caption):
        self._latest_caption = caption
        self._latest_label.setText(str(caption))

    def _on_check_failed(self, reason: Message | str) -> None:
        """Report a failed release query."""
        self._set_latest_caption(Message("Check failed"))
        self._set_status(reason, bad=True)

    def _on_progress(self, received: int, total: int) -> None:
        """Update the download progress bar."""
        if total <= 0:
            self._progress.setRange(0, 0)
            return
        self._progress.setRange(0, 100)
        self._progress.setValue(int(received * 100 / total))
        self._progress_bytes = received, total
        self._refresh_progress_format()

    def _refresh_progress_format(self):
        if self._progress_bytes is None:
            self._progress.setFormat("%p%")
            return
        received, total = self._progress_bytes
        self._progress.setFormat(tr("{received:.1f} / {total:.1f} MB  (%p%)",
                                    received=received / (1024 * 1024), total=total / (1024 * 1024)))

    def _on_download_finished(self, path: str) -> None:
        """Accept only the explicitly requested, currently verified archive."""
        self._archive = Path(path)
        self._progress.setVisible(False)
        if not self._installing or self._requested_release is None:
            self._set_status(Message("Automatic installation is temporarily disabled. Install releases manually."))
            return
        try:
            release = self._requested_release
            permitted, reason = self._installation_permission(release)
            if not permitted:
                raise InstallError(reason)
            archive = self.service.verified_archive
            if (archive is None or archive.path != self._archive.absolute()
                    or archive.version != release.tag
                    or archive.path.name != release.asset.name
                    or (release.asset.size and archive.size != release.asset.size)):
                raise TransactionError("Verified download does not match the requested release")
            self._set_status(Message("Preparing qualification update..."))
            transaction, _ = prepare_verified_update(archive)
            process, token = launch_worker(transaction)
            self._handoff = Handoff(transaction, process, token)
            self._set_status(Message("Waiting for the update worker..."))
            self._handoff_timer.start()
        except Exception as error:
            self._installation_failed(error)

    def _poll_handoff(self):
        # Stop the timer before any modal recording dialogs; never re-enter.
        self._handoff_timer.stop()
        if self._handoff is None:
            return
        try:
            if not installation_enabled(install_root(), self._requested_release):
                raise TransactionError("Update qualification permission changed")
            if not self._handoff.poll(self.parent, QApplication.instance()):
                self._handoff_timer.start()
        except Exception as error:
            self._installation_failed(error)

    def _finish_install_attempt(self):
        self._handoff_timer.stop()
        self._handoff = None
        self._requested_release = None
        self._installing = False
        self._on_stage_changed(self.service.stage)
        release = self._latest
        self._install_button.setEnabled(bool(
            not self.service.busy and release is not None and release.asset is not None
            and self._installation_permission(release)[0]))

    def _installation_failed(self, error):
        self._finish_install_attempt()
        self._set_status(Message("Installation could not be prepared: {error}", error=error), bad=True)
        # No retry or workspace removal: an unauthorised worker may still be alive.

    def _on_download_failed(self, reason: Message | str) -> None:
        """Report a failed download."""
        self._progress.setVisible(False)
        if self._installing:
            self._finish_install_attempt()
        self._set_status(reason, bad=True)

    def _on_stage_changed(self, stage: UpdateStage) -> None:
        """Disable the controls while a request is in flight."""
        busy = self._installing or stage in (UpdateStage.CHECKING, UpdateStage.DOWNLOADING,
                                             UpdateStage.VERIFYING)
        self._check_button.setEnabled(not busy)
        self._prerelease_box.setEnabled(not busy)
        if busy:
            self._install_button.setEnabled(False)

    # ------------------------------------------------------------------
    # Status line
    # ------------------------------------------------------------------

    def _set_status(self, text: Message | str | Exception, good: bool = False, bad: bool = False,
                    attention: bool = False, detail: Message | str | None = None) -> None:
        """
        Write the status line, tinted from the active theme.

        Colours are pulled from the theme rather than hard-coded so the line
        stays legible in both light and dark modes.
        """
        self._status = text
        self._status_detail = detail
        if bad:
            colour = theme_manager.active_colour("neuron_vm")
        elif good:
            colour = theme_manager.active_colour("neuron_current")
        elif attention:
            colour = theme_manager.active_colour("neuron_stimulus")
        else:
            colour = theme_manager.active_colour("text_primary")

        self._status_label.setStyleSheet(
            f"color: {colour}; font: 700 9pt; background: transparent;")
        self._refresh_status_text()

    def _refresh_status_text(self):
        text = str(self._status)
        if self._status_detail:
            text += "  " + str(self._status_detail)
        self._status_label.setText(text)


def ShowPage(self) -> None:
    """Display the GitHub page from a ``MainWindow`` instance."""
    page = getattr(self, "github_page", None)
    if page is not None:
        page.ShowPage()
    else:
        self.ui.mainbody_stackedWidget.setCurrentWidget(self.ui.page_GitHub)
