"""Display strings for the live Extracellular tools."""

from PySide6.QtCore import QCoreApplication

from spikeling_gui.preferences import localise_product_text


def tr(source, **values):
    text = localise_product_text(QCoreApplication.translate("ExtracellularScope", source))
    return text.format(**values) if values else text
