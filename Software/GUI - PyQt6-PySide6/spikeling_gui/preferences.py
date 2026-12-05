"""Non-experimental preferences and application translation loading."""
import re

from PySide6.QtCore import QCoreApplication, QLibraryInfo, QLocale, QSettings, QTranslator
from spikeling_gui.paths import resource_path
from spikeling_gui.ui.tengwar_font import TENGWAR_CODE, apply_tengwar_font, tengwar_font_available

LANGUAGE_KEY = "general/language"
LANGUAGES = (
    ("en", "English", "English"),
    ("de", "Deutsch", "German"),
    ("el", "Ελληνικά", "Greek"),
    ("es", "Español", "Spanish"),
    ("fr", "Français", "French"),
    ("it", "Italiano", "Italian"),
    ("pt_PT", "Português (Portugal)", "Portuguese"),
    (TENGWAR_CODE, "Tengwar", "Tengwar"),
)


PRODUCT_WORD = re.compile(r"(?<![\w/\\.-])Spikeling(?![\w/\\-]|\.\w)", re.IGNORECASE)


def product_name():
    return QCoreApplication.translate("ProductName", "Spikeling")


def localise_product_text(text):
    """Localise the product name in captions without changing links or identifiers."""
    name = product_name()
    return text if name == "Spikeling" else PRODUCT_WORD.sub(name, text)


def preference_store():
    """Use the same explicit INI scope as the existing theme manager."""
    return QSettings(QSettings.Format.IniFormat, QSettings.Scope.UserScope,
                     "Spikeling", "SpikelingGUI")


def translation_path(code):
    return resource_path("translations", f"spikeling_{code}.qm")


def language_available(code):
    if code == TENGWAR_CODE:
        return prepare_language(code) is not None
    return code == "en" or QTranslator().load(str(translation_path(code)))


def prepare_language(code):
    """Return loaded translators, or None if the application catalogue is missing."""
    if code == "en":
        return ()
    translator = QTranslator()
    if not translator.load(str(translation_path(code))):
        return None
    if code == TENGWAR_CODE:
        return (translator,) if not translator.isEmpty() and tengwar_font_available() else None
    qt_translator = QTranslator()
    qt_path = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    qt_catalogue = "qt" if code == "pt_PT" else "qtbase"
    if qt_translator.load(QLocale(code), qt_catalogue, "_", qt_path):
        return qt_translator, translator
    return (translator,)


def install_language(app, code, translators):
    """Apply a prepared language and retain its translators for Qt."""
    apply_tengwar_font(app, code == TENGWAR_CODE)
    previous = getattr(app, "_spikeling_translators", ())
    app._spikeling_language = code
    app._spikeling_translators = translators
    for translator in previous:
        app.removeTranslator(translator)
    for translator in translators:
        app.installTranslator(translator)


def initialise_language(app, settings=None):
    """Load the saved translation before building the splash and main UI."""
    settings = settings if settings is not None else preference_store()
    code = str(settings.value(LANGUAGE_KEY, "en"))
    translators = prepare_language(code)
    if translators is None:
        code, translators = "en", ()
    install_language(app, code, translators)
    return code
