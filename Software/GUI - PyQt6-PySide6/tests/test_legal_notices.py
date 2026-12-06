import runpy
import sys

from pathlib import Path
from unittest.mock import patch

import pytest

from spikeling_gui import legal_notices


GUI = Path(__file__).resolve().parents[1]


def fixture_notices(root):
    for relative in legal_notices.NOTICE_FILES:
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "Fixture notice: " + relative,
            encoding="utf-8",
        )


def test_reader_matches_packaging_contract():
    contract = runpy.run_path(
        str(GUI / "tools/frozen_contract.py")
    )

    assert (
        legal_notices.NOTICE_FILES
        == contract["FIRST_PARTY_NOTICE_FILES"]
    )

    notices = legal_notices.read_notices()

    assert tuple(notices) == legal_notices.NOTICE_FILES
    assert all(value.strip() for value in notices.values())


def test_complete_local_notice_text(tmp_path):
    fixture_notices(tmp_path)

    result = legal_notices.legal_notice_text(tmp_path)

    assert "without warranty" in result
    assert "not a complete" in result

    for relative in legal_notices.NOTICE_FILES:
        assert "Fixture notice: " + relative in result


@pytest.mark.parametrize("empty", [False, True])
def test_missing_or_empty_notice_refused(tmp_path, empty):
    fixture_notices(tmp_path)

    path = tmp_path / "LICENSE.txt"

    if empty:
        path.write_text("", encoding="utf-8")
    else:
        path.unlink()

    with pytest.raises(OSError, match="LICENSE.txt"):
        legal_notices.read_notices(tmp_path)


def test_frozen_resources_use_bundle_not_installation(
    tmp_path, monkeypatch
):
    bundle = tmp_path / "bundle"

    fixture_notices(bundle / "legal")

    monkeypatch.setattr(sys, "frozen", True, raising=False)

    monkeypatch.setattr(
        sys, "_MEIPASS", str(bundle), raising=False
    )

    assert legal_notices.notice_root() == bundle / "legal"
    assert len(legal_notices.read_notices()) == 7


def test_missing_frozen_root_does_not_fall_back(
    monkeypatch,
):
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.delattr(sys, "_MEIPASS", raising=False)

    with pytest.raises(OSError, match="root unavailable"):
        legal_notices.notice_root()


def test_recovery_notices_need_no_installation(capsys):
    recovery = runpy.run_path(str(GUI / "Recovery.py"))
    main = recovery["main"]

    with patch.dict(
        main.__globals__,
        {
            "_installation": lambda path: pytest.fail(
                "Licence command accessed installation"
            ),
            "_workspace": lambda path: pytest.fail(
                "Licence command accessed workspace"
            ),
        },
    ):
        assert main(["--licenses"]) == 0

    result = capsys.readouterr()

    assert "GNU GENERAL PUBLIC LICENSE" in result.out
    assert "THIRD_PARTY_NOTICES.md" in result.out
    assert not result.err


def test_recovery_missing_notices_returns_failure(capsys):
    recovery = runpy.run_path(str(GUI / "Recovery.py"))
    main = recovery["main"]

    with patch.object(
        legal_notices,
        "legal_notice_text",
        side_effect=OSError("test missing notice"),
    ):
        assert main(["--licenses"]) == 1

    assert "test missing notice" in capsys.readouterr().err


def test_recovery_notice_flag_cannot_combine_with_action():
    recovery = runpy.run_path(str(GUI / "Recovery.py"))

    with pytest.raises(SystemExit) as exc:
        recovery["main"](["--licenses", "status"])

    assert exc.value.code == 2


def test_gui_notice_viewer_opens_offline(monkeypatch, qt_app=None):
    from PySide6.QtWidgets import QApplication, QDialog
    from types import SimpleNamespace
    from spikeling_gui.features.about.page import AboutPage

    app = QApplication.instance() or QApplication([])
    observed = []

    class FakeButton:
        def text(self):
            return "Software Licence"

    class FakeHost:
        ui = SimpleNamespace(
            About_SoftwareLicence=FakeButton()
        )

        page = None

    def inspect(dialog):
        from PySide6.QtWidgets import QPlainTextEdit

        viewer = dialog.findChild(QPlainTextEdit)

        assert viewer is not None
        assert viewer.isReadOnly()
        assert "GNU GENERAL PUBLIC LICENSE" in viewer.toPlainText()

        observed.append(dialog.windowTitle())
        return 0

    monkeypatch.setattr(QDialog, "exec", inspect)

    AboutPage.show_software_notices(FakeHost())

    assert observed == ["Software Licence"]
