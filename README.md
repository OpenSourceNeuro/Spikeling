# Spikeling

A model neuron for hands-on neuroscience teaching. Stimulate the board with light or current, connect model synapses, or explore a simulated neuron in the desktop application.

[Teaching guide](https://opensourceneuro.github.io/Spikeling/) · [Open Source Neuro](https://www.opensourceneuro.com/) · [Source guide](Governance/Repository-Architecture.md) · [Citation](CITATION.cff)

## Start an experiment

1. Identify your board by its silkscreen and read the [hardware limitations](Hardware/KNOWN_LIMITATIONS.md).
2. Choose the [firmware for that board](Firmware/) and the [desktop release](Software/#desktop-downloads) for your operating system.
3. Use the [teaching resources](Documentation/docs/teaching-hub/teaching-resources.md) to record a response. Compare the model trace with the physical output and report the board revision and software versions.

V2.5 is the through-hole design in development. It has never been manufactured, sold or used and will have no battery circuit. The archived V2.5 firmware is an earlier development snapshot. V3.2 is a documented reference design with a known battery-circuit defect. V3.3 is a separate development effort to correct that circuit.

## Source and design files

| Area | Contents |
| --- | --- |
| [Hardware](Hardware/) | [V2 development](Hardware/Spikeling_V2/) and [V3.2 portable KiCad source](Hardware/Spikeling_V3/PCB/V3.2/) |
| [Firmware](Firmware/) | [V2](Firmware/Spikeling_V2/), [V2.5](Firmware/Spikeling_V2.5/) and [V3](Firmware/Spikeling_V3/) sketches and [library notices](Firmware/Source-Release-Notices/) |
| [Software](Software/) | [Desktop Python entry point](Software/GUI%20-%20PyQt6-PySide6/Main.py), release links and Android development status |
| [Documentation](Documentation/) | Website source, lessons, data and [website credits](Documentation/docs/community/website-notices.md) |
| [Archives](Archives/) | Original authors, historical licences and version cross-references |

## Citation and reuse

Cite [Baden et al., PLOS Biology (2018)](https://doi.org/10.1371/journal.pbio.2006760) and identify the revision you used. See [contributors](Governance/AUTHORS.md), [scientific provenance](Governance/PROVENANCE.md) and [component-specific licences](Governance/LICENSING.md). Check [third-party notices](Governance/THIRD_PARTY_NOTICES.md) and [redistribution requirements](Governance/REDISTRIBUTION.md) before sharing a package or pre-flashed board.
