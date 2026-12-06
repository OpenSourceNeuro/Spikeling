"""Scientific consistency of the 20 stable neuron preset IDs."""

from pathlib import Path
import re

import pytest

from spikeling_gui.neuron_presets import IzhikevichNeurons


REPOSITORY = Path(__file__).resolve().parents[3]

FIRMWARE_TARGETS = (
    "Spikeling_V3",
    "Spikeling_V2.5",
    "Spikeling_V2",
)


def read_firmware_presets(target):
    header = (
        REPOSITORY
        / "Firmware"
        / target
        / "Izhikevich_parameters.h"
    )

    assert header.is_file(), f"Missing firmware source: {header}"

    source = header.read_text(encoding="utf-8")

    table = source.split(
        "IzhikevichParams izhikevich[] = {", 1
    )[1].split("};", 1)[0]

    rows = re.findall(r"\{([^{}]+)\}", table)

    return [
        tuple(
            float(value.strip().rstrip("fF"))
            for value in row.split(",")
        )
        for row in rows
    ]


def test_stable_desktop_preset_ids():
    assert len(IzhikevichNeurons) == 20

    assert [row[5] for row in IzhikevichNeurons] == list(range(20))

    assert all(len(row) == 6 for row in IzhikevichNeurons)


@pytest.mark.parametrize("target", FIRMWARE_TARGETS)
def test_all_desktop_presets_match_firmware(target):
    firmware = read_firmware_presets(target)

    assert len(firmware) == 20

    for index, (desktop, board) in enumerate(
        zip(IzhikevichNeurons, firmware)
    ):
        assert len(board) == 5

        assert tuple(desktop[:5]) == board, (
            f"Scientific parameter mismatch: "
            f"{target}, preset {index}, "
            f"desktop={desktop[:5]}, firmware={board}"
        )
