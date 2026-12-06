# Hardware qualification and known limitations

## Release scope

The Spikeling v3.2.1 release preparation focuses on firmware,
software and documentation qualification. It does not introduce
a new electrical hardware revision.

The ongoing V2.5 through-hole hardware redesign is outside
this release scope.

## Legacy V2.5 hardware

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

## V3.2 hardware

The release retains the previously published V3.2 PCB geometry.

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
