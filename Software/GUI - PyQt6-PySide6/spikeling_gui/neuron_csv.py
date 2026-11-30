"""Shared neuron CSV schema; accept headers written by older generators."""
import csv
from math import isfinite

NEURON_COLUMNS = (
    "a", "b", "c", "d", "PhotoGain (%)", "PhotoDecay (1/ms)", "PhotoRecovery (1/ms)",
    "Syn1 Gain (%)", "Syn1 Decay (1/ms)", "Syn2 Gain (%)", "Syn2 Decay (1/ms)",
)


class NeuronCsvError(ValueError):
    """An import error with a translatable template and literal CSV details."""

    def __init__(self, source, **values):
        self.source = source
        self.values = values
        super().__init__(source.format(**values))


def read_neuron_csv(path):
    """Read the first parameter row, preserving historical multi-row behavior.

    Whitespace-insensitive header matching handles legacy generator spellings.
    Do not impose new generator exploration limits on previously saved models.
    """
    try:
        return _read_neuron_csv(path)
    except csv.Error as error:
        raise NeuronCsvError("Cannot read neuron CSV: {error}", error=error) from error


def _read_neuron_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as stream:
        rows = csv.reader(stream)
        headers = next(rows, [])
        normalized = ["".join(header.split()) for header in headers]
        indices = []
        for name in NEURON_COLUMNS:
            key = "".join(name.split())
            if normalized.count(key) != 1:
                raise NeuronCsvError("Neuron CSV must contain exactly one {name} column.", name=name)
            indices.append(normalized.index(key))
        row = next((row for row in rows if any(cell.strip() for cell in row)), None)
        if row is None:
            raise NeuronCsvError("The neuron CSV contains no parameter row.")
        try:
            parameters = tuple(float(row[index]) for index in indices)
        except (ValueError, IndexError, OverflowError) as error:
            raise NeuronCsvError("Neuron parameters must be numeric and complete.") from error
        if not all(isfinite(value) for value in parameters):
            raise NeuronCsvError("Neuron parameters must be finite numbers.")
        return parameters


# Hardware command domains (Firmware/Spikeling_V3/Serial_validation.h).
# CSV decay coefficients are fractions, not the thousandths sent by SD11/SD21.
_BOARD_LIMITS = (
    (0, 1), (-2, 2), (-100, 29), (-100, 100),
    (-100, 100), (0, 1), (0, 1),
    (-100, 100), (0, 1), (-100, 100), (0, 1),
)


def validate_board_neuron(parameters):
    """Preflight the entire board preset before any serial command can be sent.

    Leave generic CSV reading and emulator imports backward compatible.
    """
    if len(parameters) != len(NEURON_COLUMNS):
        raise NeuronCsvError("Neuron parameters must be numeric and complete.")
    for name, value, (lower, upper) in zip(NEURON_COLUMNS, parameters, _BOARD_LIMITS):
        if not isfinite(value) or not lower <= value <= upper:
            raise NeuronCsvError(
                "{name}: board requires a finite value between {lower:g} and {upper:g}.",
                name=name, lower=lower, upper=upper,
            )
    return parameters
