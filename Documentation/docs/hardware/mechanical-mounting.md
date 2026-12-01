# Mechanical mounting

This guide describes mechanical assembly of **Spikeling V3.2**, including the PCB support, acrylic cover artwork, fastening hardware and cable access. Its purpose is to protect the electronics while retaining access to the controls, optical input and electrical connectors used in teaching experiments.

Complete the unpowered inspection and USB-only commissioning in [Assembly](assembly.md) before fitting the cover. Disconnect all power sources, including any battery, before making mechanical changes. See [Safety and handling](safety-and-handling.md) for general precautions.

!!! important "Scope and evidence"
    PCB dimensions and mounting-hole positions below are derived from the production exports at commit `b8657ae6f069321f6cc683c34aa8d6272b151798`. The acrylic design files are available, but their dimensions, material thickness, fastening stack and fit have not been independently validated in this documentation pass. The guide is a proposed assembly and inspection procedure, not a released mechanical manufacturing specification. Do not apply V3.2 dimensions to V2.5 or archived revisions.

## PCB geometry

The V3.2 `Edge_Cuts` Gerber defines a nominal 120 mm × 80 mm rectangular outline with 1 mm corner radii. Dimensions refer to the profile centreline, not the plotted line thickness. The four mounting holes form an 88 mm × 45 mm rectangular pattern.

| Feature | Nominal exported geometry |
| --- | --- |
| PCB width | 120 mm |
| PCB height | 80 mm |
| Corner radius | 1 mm |
| Mounting-hole horizontal pitch | 88 mm |
| Mounting-hole vertical pitch | 45 mm |
| Mounting-hole drill diameter | 3.2 mm (plated-drill export) |

Use a top-view coordinate system with the origin at the upper-left PCB corner, X increasing rightwards and Y increasing downwards. The following table converts the placement CSV's negative Y coordinates to positive downward distances.

| Mounting hole | X (mm) | Y (mm) |
| --- | ---: | ---: |
| H1 | 16 | 17.5 |
| H2 | 104 | 17.5 |
| H3 | 16 | 62.5 |
| H4 | 104 | 62.5 |

The absolute Gerber/drill origin differs from the placement export origin. In the drill file, the four corresponding locations are X = 116/204 mm and Y = −67.5/−112.5 mm. All four appear under tool T10 (3.200 mm) in the plated-through-hole file. Do not interpret that nominal drill diameter as a guaranteed finished bore after plating or assume that mounting-hole copper is electrically isolated.

Confirm the board outline, finished hole diameter, mounting-hole copper and local component clearances in the current KiCad project and on a received PCB before selecting hardware or manufacturing a cover.

## Acrylic cover fabrication

The [Cover directory](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/Cover/) provides the V3 cover artwork and machine-oriented files. It does not by itself establish the material specification, finished dimensions or machine settings.

| File | Intended use |
| --- | --- |
| [Spikeling-v3_Cover.ai](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/Cover/Spikeling-v3_Cover.ai) | Editable Illustrator artwork |
| [SpikelingV3_CoverFront_Cut.dxf](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/Cover/SpikelingV3_CoverFront_Cut.dxf) | Vector cutting geometry |
| [SpikelingV3_CoverFront_Cut.dwg](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/Cover/SpikelingV3_CoverFront_Cut.dwg) | Alternative CAD drawing format |
| [Spikeling3.2.rld](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/Cover/Spikeling3.2.rld) | Laser-project file; verify software and controller compatibility |
| [Engraving PNG](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/Cover/SpikelingV3_CoverFront_Engraving.png) / [BMP](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/Cover/SpikelingV3_CoverFront_Engraving.bmp) | Raster engraving artwork; verify physical scale and registration |

Visual references: [cutting preview](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Documentation/Images/README/spikeling-v3-cover-cut.png) and [engraving preview](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Documentation/Images/README/spikeling-v3-cover-engraving.png). These previews are not dimensioned fabrication sources. The PCB outline does not establish the cover's outer dimensions.

### Prepare the fabrication files

1. Select the cover revision and open the editable vector cutting file in compatible CAD or laser software. Check units, scale, contour closure, duplicated paths and orientation.
2. Compare the mounting pattern and all openings against the actual PCB and components. Use the hole-to-hole distances above as an independent scale check. Do not rescale only one axis to force alignment.
3. Import engraving artwork at its intended physical size. Align it to the cutting geometry using shared landmarks; verify that labels correspond to the actual control and connector positions.
4. Identify cutting and engraving operations separately. Check whether artwork must be mirrored for engraving on the underside of a transparent panel; this depends on the selected finish and viewing side.
5. Select a material and thickness compatible with the fabrication equipment and the verified mechanical stack. Use a test coupon to establish cutting kerf, hole fit and engraving legibility. Do not infer settings from the stored laser project or use a universal kerf compensation.
6. Fabricate and dry-fit one prototype before making a batch. Verify the panel remains flat and the openings do not bind moving controls.

!!! warning "Laser fabrication"
    Use only materials approved for the particular machine, with suitable extraction, fire precautions and supervision. Do not laser-cut PVC or unidentified plastics. Use the machine manufacturer's instructions and local workshop safety procedures; laser power, speed and focus settings are not specified here.

## Standoffs and spacers

Support the PCB at its four intended mounting holes. An M3 fastener is a plausible candidate for a nominal 3.2 mm drill, but confirm actual finished bore, head diameter and mounting clearance first. Thread type, length, spacer height and material are not yet specified by a validated mechanical BOM.

The assembly may use separate lower supports and upper cover spacers, or another mounting stack that provides equivalent mechanical and electrical protection. Do not rely on potentiometer shafts, soldered connector housings or component bodies to carry the structural load of the panel.

### Determine the required clearances

| Location | Check on the actual assembly |
| --- | --- |
| Above PCB | Tallest component, switch travel, potentiometer rotation and knob engagement |
| Below PCB | Solder joints, protruding pins, bottom-side parts and fastener clearance |
| At board edges | USB-C and TRS plug bodies, insertion/removal path and cable bend radius |
| Optical region | Photodiode field of view, external LED alignment and unwanted reflections |
| Around mounting holes | Washer/head footprint, copper and neighbouring components |

The placement export lists `BT1`, `D15` and `J7` on the bottom side. Check their actual protrusion, soldering and accessibility when selecting lower supports. Through-hole leads on the top-side assembly can also protrude underneath. Placement coordinates describe footprint locations, not component heights or complete clearance envelopes.

Choose lower standoff height using the maximum measured underside protrusion plus a verified clearance allowance. Choose upper spacer height using the measured top-side component envelope, cover thickness and usable control shaft length. Measure from consistent reference surfaces and check both assembled and actuated positions. If a lower plate is used, repeat the clearance check against its inner surface.

Insulating spacers or washers are appropriate where electrical isolation is needed. Metal fasteners must not bridge pads, traces, exposed copper or ground domains; verify continuity against the intended design before powering the board. Tighten evenly without bending the PCB or using the screws to pull misaligned holes into position.

## Finishing washers / countersinks

Acrylic is susceptible to cracking under concentrated load. Use a flat bearing surface or a compatible washer and apply only sufficient clamping force to retain the panel. Do not specify a universal tightening torque without the fastener and material specifications.

Use countersunk hardware only where the cover geometry, remaining material thickness and manufacturing process support it. Do not force a countersunk head into a plain laser-cut hole. Confirm that washers do not obscure legends or bind controls and that screw ends do not protrude into the electronics or touch the work surface.

Deburr and clean the fabricated parts using material-compatible methods. Remove chips and dust before bringing the panel near the electronics; avoid aggressive solvents or treatments that may damage the acrylic or its engraving.

## Rubber feet and vibration control

Fit non-conductive, stable feet to the intended supporting surface, rather than pressing adhesive pads against electronic components or solder joints. Check stability while inserting cables, rotating potentiometers and pressing buttons. Ensure that the feet provide sufficient clearance for all underside components and fastener ends and that the board does not rock on a flat surface.

Feet are mechanical accessories, not an electrical safety or insulation certification. Avoid covering required access, ventilation or inspection areas. Replace worn or detached feet and recheck stability after transport.

## Cable strain relief

Leave enough space for the actual USB and TRS plug housings; a connector's PCB footprint does not define the complete cable envelope. Ensure the USB-C cable and all six signal jack positions remain accessible, including bottom-side J7 if fitted. Consult the [connector reference](../reference/pinout-and-connectors.md) for functions and limitations.

For permanent classroom stations, secure cables to an independent support or suitable enclosure feature, leaving a service loop and avoiding a tight bend at the plug. Do not place cable ties where they load solder joints, obstruct switches or apply force to the photodiode. Do not lift the board by its cables or knobs. Disconnect cables by gripping the plug body.

## Mechanical assembly sequence

1. Power down, disconnect USB, remove any battery connection and disconnect all signal cables. Use appropriate ESD precautions.
2. Inspect the panel, holes and hardware for burrs, cracks, debris and incompatible dimensions. Dry-fit without force.
3. Install lower supports at H1–H4 and verify underside clearance. Fit upper spacers as appropriate; check the selected hardware against the mounting-hole copper.
4. Place the cover over the controls and confirm alignment of each opening. Install and tighten fasteners evenly. Fit knobs only after confirming free shaft motion and adequate engagement.
5. Verify button travel, connector access, photodiode exposure, indicator visibility and unobstructed component clearances. Fit the feet or base if used.
6. Inspect for unintended conductive contact and loose hardware. Only after inspection passes, reconnect USB and repeat the relevant functional tests in [Assembly](assembly.md), including optical stimulation and physical control operation.

## Mechanical BOM and acceptance record

The electronics BOM in [Bill of materials](bom.md) is not a complete mechanical parts list. Record the following for a verified build; the quantities below describe design intent or candidate hardware, not an approved purchasing list.

| Item | Quantity or selection to record | Specification to record |
| --- | --- | --- |
| Front cover | As fitted | Material, thickness, drawing revision, engraving side |
| Lower base, if used | As fitted | Material, thickness, geometry |
| PCB mounting locations | 4 | Finished hole size, electrical connection and clearances |
| Upper/lower spacers | As fitted | Material, thread, length, quantity |
| Screws, nuts and washers | As fitted | Thread, length, head style, material, quantity |
| Knobs | Up to seven control shafts | Shaft interface, diameter, height and quantity |
| Feet | As fitted | Height, material, location and quantity |
| Cable retention, if used | As fitted | Type, location and compatible cable size |

Record the PCB revision, cover file revision, fabrication equipment, material, measured thickness, kerf test, fastener details and fit-test results. Preserve photographs of the top and underside of the assembled unit and the actual source geometry used to fabricate it.

### Final inspection checklist

- [ ] Correct PCB and cover revisions identified; artwork and openings aligned.
- [ ] Four mounting locations correctly supported, with no board distortion or forced alignment.
- [ ] No screw, washer, spacer or cover contacts unintended conductive areas or components.
- [ ] Bottom-side components, solder joints and screw ends clear the supporting surface.
- [ ] All knobs and buttons move freely; USB and signal cables insert and remove without obstruction.
- [ ] Photodiode access, optical stimulus alignment and indicator visibility are satisfactory.
- [ ] No cracks, sharp edges, loose hardware or debris; unit remains stable during use.
- [ ] USB-only post-assembly functional tests passed; configuration and evidence recorded.

## Design references and outstanding validation

- [PCB outline Gerber](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/production/Spikeling_v3.2-Edge_Cuts.gbr), [plated drill file](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/production/Spikeling_v3.2-PTH.drl) and [placement CSV](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/production/positions.csv).
- [PCB design sources](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/) and [populated PCB photograph](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Documentation/Images/README/spikeling-v3.2-top.png).
- [Hardware README](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/) and [revision guide](revisions.md).

Before treating the mechanical assembly as a reproducible manufacturing package, validate the cover CAD geometry, exact material and thickness, fastener and spacer specifications, mounting-hole electrical connectivity, component height envelopes, tolerances and finished prototype fit. Update this page and the mechanical BOM with measured results rather than inferred dimensions.
