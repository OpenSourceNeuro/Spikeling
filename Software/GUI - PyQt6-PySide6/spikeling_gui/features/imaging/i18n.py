"""Texts shared by the live imaging page and its indicator preview."""

from PySide6.QtCore import QCoreApplication

from spikeling_gui.preferences import localise_product_text


def tr(source, **values):
    text = localise_product_text(QCoreApplication.translate("ImagingSimulation", source))
    return text.format(**values) if values else text
