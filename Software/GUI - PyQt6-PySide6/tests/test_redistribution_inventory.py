import json
import runpy

from pathlib import Path
from types import SimpleNamespace

import pytest


ROOT = Path(__file__).resolve().parents[1]

MODULE = ROOT / "tools" / "redistribution_inventory.py"


def test_capture_records_ownership_and_notice_hashes(
    tmp_path, monkeypatch
):
    namespace = runpy.run_path(str(MODULE))
    capture = namespace["capture"]

    repo = tmp_path / "repo"
    gui = repo / "Software" / "GUI"
    gui.mkdir(parents=True)

    env = tmp_path / "env"
    env.mkdir()

    module = env / "example.py"
    module.write_text("value = 1", encoding="utf-8")

    notice = env / "LICENSE"
    notice.write_text("test notice", encoding="utf-8")

    project = gui / "project.py"
    project.write_text("pass", encoding="utf-8")

    owner = "python:example==1.0"

    monkeypatch.setitem(
        capture.__globals__,
        "git_identity",
        lambda repo: {
            "source_commit": "a" * 40,
            "working_tree_dirty": False,
        },
    )

    monkeypatch.setitem(
        capture.__globals__,
        "owner_index",
        lambda environment: (
            {module: {owner}},
            {owner: {"name": "example", "version": "1.0"}},
            {owner: {notice: "LICENSE"}},
        ),
    )

    analysis = SimpleNamespace(
        pure=[
            ("example", str(module), "PYMODULE"),
            ("project", str(project), "PYMODULE"),
        ],
        binaries=[
            ("missing.dll", str(env / "missing.dll"), "BINARY"),
        ],
        datas=[],
        scripts=[],
        zipfiles=[],
    )

    output = tmp_path / "evidence"

    result = capture(
        analysis, gui, "windows", output,
        environment=env,
    )

    assert result["summary"]["collection_entries"] == 3
    assert result["summary"]["identified_components"] == 1
    assert result["summary"]["unavailable_sources"] == 1

    assert result["review_status"] == "REVIEW_REQUIRED"
    assert result["redistribution_compliance_established"] is False
    assert result["post_build_binary_verified"] is False

    persisted = json.loads(
        (output / "windows" / "inventory.json").read_text(
            encoding="utf-8"
        )
    )

    assert persisted == result

    matching = next(
        row for row in result["collection_entries"]
        if row["destination"] == "example"
    )

    assert matching["owners"] == [owner]
    assert matching["source"] == "example.py"
    assert matching["sha256"] == namespace["digest"](module)

    candidate = result["notice_candidates"][0]

    candidate_file = (
        output / "windows" / candidate["evidence_path"]
    )

    assert candidate_file.read_bytes() == notice.read_bytes()
    assert candidate["review_status"] == "UNREVIEWED"

    assert (
        candidate["sha256"]
        == namespace["digest"](candidate_file)
    )

    assert str(tmp_path) not in json.dumps(result)

    with pytest.raises(FileExistsError):
        capture(
            analysis, gui, "windows", output,
            environment=env,
        )


def test_capture_rejects_repository_output(tmp_path):
    namespace = runpy.run_path(str(MODULE))

    repo = tmp_path / "repo"
    gui = repo / "Software" / "GUI"
    gui.mkdir(parents=True)

    with pytest.raises(ValueError, match="outside repository"):
        namespace["capture"](
            SimpleNamespace(),
            gui,
            "windows",
            repo / "evidence",
        )


def test_capture_rejects_unknown_target(tmp_path):
    namespace = runpy.run_path(str(MODULE))

    with pytest.raises(ValueError, match="Unknown packaging"):
        namespace["capture"](
            SimpleNamespace(),
            tmp_path,
            "unknown",
            tmp_path / "evidence",
        )
