"""Display messages for Imaging Data Analysis, with stable English export text."""

from PySide6.QtCore import QCoreApplication
from PySide6.QtWidgets import QLabel, QLineEdit, QPushButton

from spikeling_gui.preferences import localise_product_text


def tr(source, *values):
    text = localise_product_text(QCoreApplication.translate("ImagingAnalysis", source))
    if not values:
        return text
    return text.format(*(display(value) if isinstance(value, (Message, BaseException)) else value
                         for value in values))


class Message(str):
    """Keep the original message in exports and resolve its GUI text on demand."""

    def __new__(cls, source, *values):
        text = super().__new__(cls, source.format(*values) if values else source)
        text.source = source
        text.values = values
        return text


def display(value):
    if isinstance(value, Message):
        return tr(value.source, *value.values)
    if isinstance(value, BaseException):
        if len(value.args) == 1:
            return display(value.args[0])
        return str(value)
    if isinstance(value, str):
        return tr(value)
    return value


def set_text(widget, message):
    widget._imaging_analysis_text = message
    widget.setText(str(display(message) if isinstance(message, Message) else message))


def set_notices(widget, messages):
    widget._imaging_analysis_notices = tuple(messages)
    widget.setToolTip("\n".join(display(message) for message in widget._imaging_analysis_notices))


def refresh_text(page):
    for widget_type in (QLabel, QLineEdit, QPushButton):
        for widget in page.findChildren(widget_type):
            if hasattr(widget, "_imaging_analysis_text"):
                set_text(widget, widget._imaging_analysis_text)
            if hasattr(widget, "_imaging_analysis_notices"):
                set_notices(widget, widget._imaging_analysis_notices)
