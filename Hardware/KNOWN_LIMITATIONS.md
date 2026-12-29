# Hardware limitations

V2.5 is the through-hole design in development. It has never been manufactured, sold or used and will have no battery circuit. The archived V2.5 firmware is an earlier development snapshot. V3.2 is a documented reference design with a known battery-circuit defect. V3.3 is a separate development effort to correct that circuit.

## Historical engineering observations

### V2.5 development history

The KiCad project migration was assessed against the previously
published hardware sources.

Qualification results:

- 46 component records compared, with no differences.
- 170 pin-to-net connections compared, with no differences.
- 724 changed PCB net assignments compared, with no mismatches.
- Manufacturing exports found equivalent.
- No additional DRC errors or warnings identified.
- No unconnected items reported.

The historical PCB retains 52 DRC errors and 98 DRC warnings
under the KiCad 10.0.1 test configuration.

These results establish non-regression, not absolute DRC
compliance or new physical hardware qualification.

Historical DRC findings should be addressed during the
through-hole hardware redesign.

### V3.2 hardware

The V3.2 source packet retains the documented PCB geometry.

New mechanical model assets and associated PCB model-reference
changes are deferred pending provenance, redistribution-rights
and mechanical-accuracy verification.

An obsolete machine-specific PADS footprint library reference
has been removed after confirming that its library nickname
was unused by the PCB and schematic.

The project still contains historical dependencies on custom
footprint and imported schematic symbol libraries.

Embedded PCB footprints and schematic symbols are available,
but complete independent library editing and updating have
not yet been qualified.

## Outstanding hardware work

- Reconstruct portable custom footprint libraries.
- Reconstruct historical imported symbol libraries.
- Establish third-party asset provenance and redistribution rights.
- Verify mechanical model dimensions and transformations.
- Resolve machine-specific library dependencies.
- Address historical DRC findings in the V2.5 redesign.
- Perform electrical and manufacturing qualification of new hardware.

See the repository licensing and third-party notices for
additional provenance requirements.



See the [portable PCB packet](Spikeling_V3/PCB/V3.2/) for the revision with local libraries. The older findings concern the earlier files.
