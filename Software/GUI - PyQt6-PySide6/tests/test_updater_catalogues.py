"""Catalogue tooling must preserve existing work and format placeholders."""
import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location(
    "updater_catalogues", Path(__file__).resolve().parents[1] / "tools/updater_catalogues.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def fixture(body=""):
    return '<?xml version="1.0" encoding="utf-8"?>\n<TS>\n    <context>\n        <name>GitHubPage</name>\n' + body + '    </context>\n</TS>\n'


def test_translation_table_placeholders():
    rows = module.load_rows()
    assert len(rows) == 59
    assert all(sum(bool(row[locale]) for row in rows.values()) >= 27 for locale in module.LOCALES)


def test_preserve_existing_and_add_missing():
    text = fixture('        <message><source>Keep</source><translation>Existant</translation></message>\n')
    updated, count, missing = module.planned_text(text, "fr", {"Keep", "New {error}"},
                                                   {"New {error}": {"fr": "Nouveau {error}"}})
    assert count == 1 and not missing
    assert '        <message><source>Keep</source><translation>Existant</translation></message>' in updated
    assert module.catalogue(updated)["New {error}"].text == "Nouveau {error}"
    assert module.planned_text(updated, "fr", {"Keep", "New {error}"}, {}) == (updated, 0, [])


def test_missing_translation_is_reported():
    text = fixture()
    assert module.planned_text(text, "fr", {"Missing"}, {}) == (text, 0, ["Missing"])


@pytest.mark.parametrize("tag", ['<translation type="unfinished"/>',
                                 '<translation type="unfinished" />',
                                 '<translation type="unfinished"> </translation>'])
def test_empty_unfinished_entry_is_completed(tag):
    text = fixture(f'<message><source>Keep</source>{tag}</message>')
    updated, count, missing = module.planned_text(text, "fr", {"Keep"}, {"Keep": {"fr": "Garder"}})
    assert (count, missing) == (1, [])
    assert updated == text.replace(tag, '<translation>Garder</translation>')
    assert module.planned_text(updated, "fr", {"Keep"}, {}) == (updated, 0, [])


@pytest.mark.parametrize("tag", ['<translation type="unfinished">Draft</translation>',
                                 '<translation type="obsolete"/>',
                                 '<translation type="vanished"/>', '<translation/>'])
def test_other_existing_entries_are_not_overwritten(tag):
    text = fixture(f'<message><source>Keep</source>{tag}</message>')
    assert module.planned_text(text, "fr", {"Keep"}, {"Keep": {"fr": "Garder"}}) == (text, 0, ["Keep"])


def test_unfinished_without_reviewed_translation():
    text = fixture('<message><source>Keep</source><translation type="unfinished"/></message>')
    assert module.planned_text(text, "fr", {"Keep"}, {}) == (text, 0, ["Keep"])


def test_unfinished_repair_rejects_bad_placeholders():
    text = fixture('<message><source>Keep {error}</source><translation type="unfinished"/></message>')
    with pytest.raises(ValueError, match="Placeholder mismatch"):
        module.planned_text(text, "fr", {"Keep {error}"}, {"Keep {error}": {"fr": "Garder {wrong}"}})


def test_multiline_tsv_keys_normalised(tmp_path):
    import csv
    path = tmp_path / "table.tsv"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\r\n")
        writer.writerow(["source", *module.LOCALES])
        writer.writerow(["One\r\n\r\nTwo {error}", "", "", "", "", "", "Um\r\n\r\nDois {error}"])
    rows = module.load_rows(path)
    source = "One\n\nTwo {error}"
    assert rows[source]["pt_PT"] == "Um\n\nDois {error}"
    updated, count, missing = module.planned_text(fixture().replace("\n", "\r\n"), "pt_PT", {source}, rows)
    assert (count, missing) == (1, [])
    assert module.catalogue(updated)[source].text == "Um\n\nDois {error}"


def test_normalised_duplicate_keys_refused(tmp_path):
    import csv
    path = tmp_path / "table.tsv"
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\r\n")
        writer.writerow(["source", *module.LOCALES])
        for source in ("One\r\nTwo", "One\nTwo"):
            writer.writerow([source, "", "", "", "", "", ""])
    with pytest.raises(ValueError, match="duplicate"):
        module.load_rows(path)


def test_existing_wrong_placeholder_is_reported():
    text = fixture('<message><source>Keep {error}</source><translation>Garder {wrong}</translation></message>')
    assert module.planned_text(text, "fr", {"Keep {error}"}, {}) == (text, 0, ["Keep {error}"])


def test_duplicate_sources_refused():
    body = '<message><source>A</source><translation>B</translation></message>'
    with pytest.raises(ValueError, match="Duplicate"):
        module.catalogue(fixture(body * 2))


def test_extract_multiline_literal(tmp_path):
    updates = tmp_path / "spikeling_gui/updates"
    updates.mkdir(parents=True)
    (updates / "page.py").write_text('Message("One " "two")\ntr("Three")\ntr(dynamic)\n', encoding="utf-8")
    assert module.messages(tmp_path) == {"One two", "Three"}
