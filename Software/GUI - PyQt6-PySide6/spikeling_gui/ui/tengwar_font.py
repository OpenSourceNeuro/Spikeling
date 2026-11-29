"""Local glyph fallback for the offline Tecendil catalogue."""

from PySide6.QtGui import QFont, QFontDatabase, QRawFont

from spikeling_gui.paths import resource_path


TENGWAR_CODE = "tengwar"
FONT_FILE = "AlcarinTengwar-Regular.otf"


def font_path():
    return resource_path("resources", "fonts", FONT_FILE)


def tengwar_font_available():
    font = QRawFont(str(font_path()), 18)
    return font.isValid() and any(font.glyphIndexesForString(chr(0xE01A)))


def apply_tengwar_font(app, enabled):
    active = getattr(app, "_spikeling_tengwar_font", None)
    if enabled and active is None:
        font_id = QFontDatabase.addApplicationFont(str(font_path()))
        families = QFontDatabase.applicationFontFamilies(font_id)
        if not families:
            raise RuntimeError(f"Could not load {FONT_FILE}")
        # Prefer Alcarin for glyphs missing in the GUI fonts. Keeping the
        # original family first preserves the appearance of Latin text.
        gui_families = {*app.font().families(), "Segoe UI", "Arial", "Helvetica", "sans-serif"}
        original = {name.casefold(): QFont.substitutes(name) for name in gui_families if name}
        for name, previous in original.items():
            QFont.removeSubstitutions(name)
            QFont.insertSubstitutions(name, [families[0], *previous])
        app._spikeling_tengwar_font = font_id, original
    elif not enabled and active is not None:
        font_id, original = active
        for name, previous in original.items():
            QFont.removeSubstitutions(name)
            QFont.insertSubstitutions(name, previous)
        QFontDatabase.removeApplicationFont(font_id)
        app._spikeling_tengwar_font = None
