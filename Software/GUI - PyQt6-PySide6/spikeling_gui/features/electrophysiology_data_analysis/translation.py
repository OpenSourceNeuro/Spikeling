"""Presentation text for electrophysiology data analysis."""
from PySide6.QtCore import QCoreApplication, QSignalBlocker, Qt


CONTEXT = "ElectrophysiologyDataAnalysis"


def tr(source, **values):
    text = QCoreApplication.translate(CONTEXT, source)
    return text.format(**values) if values else text


def add_choice(combo, label, key, *, unit=None):
    index = combo.count()
    combo.addItem(tr(label, unit=tr(unit)) if unit else tr(label), key)
    combo.setItemData(index, (label, unit), Qt.UserRole + 1)


def refresh_choices(combo):
    with QSignalBlocker(combo):
        for index in range(combo.count()):
            data = combo.itemData(index, Qt.UserRole + 1)
            if data is not None:
                label, unit = data
                combo.setItemText(index, tr(label, unit=tr(unit)) if unit else tr(label))


def signal_caption(source):
    # CSV headers are stable identifiers. Only the plot caption is translated.
    for number, template in (
        (1, "Synapse 1 Input ({unit})"),
        (2, "Synapse 2 Input ({unit})"),
    ):
        prefix = f"Synapse {number} Input ("
        if source.startswith(prefix) and source.endswith(")"):
            return tr(template, unit=tr(source[len(prefix):-1]))
    return tr(source)


def source_text(combo):
    source, unit = combo.currentData(Qt.UserRole + 1)
    return source.format(unit=unit) if unit else source


class AnalysisError(ValueError):
    """Keep the message translatable while an analysis error is displayed."""

    def __init__(self, source, **values):
        self.source = source
        self.values = values
        super().__init__(source.format(**values))

    def __str__(self):
        return tr(self.source, **{field: tr(value) if field in ("field", "channel") else value
                                  for field, value in self.values.items()})
