"""Deferred translation for update messages that outlive language changes."""

from PySide6.QtCore import QCoreApplication

from spikeling_gui.preferences import localise_product_text


class Message:
    def __init__(self, source, **values):
        self.source = source
        self.values = values

    def __str__(self):
        text = localise_product_text(QCoreApplication.translate("GitHubPage", self.source))
        return text.format(**self.values)


def tr(source, **values):
    return str(Message(source, **values))
