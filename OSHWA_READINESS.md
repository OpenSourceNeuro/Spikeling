# Spikeling V3.2 - OSHWA certification readiness

## Status

**NOT READY FOR SUBMISSION**

This is a technical readiness register. It does not
constitute certification, electrical safety approval,
manufacturing authorisation or a legal determination
of ownership.

## Proposed certification scope

Product: Spikeling V3.2.

Hardware: existing ESP32-S3-based V3.2 design.

Firmware: corresponding maintained V3 firmware.

Software: maintained desktop software required to
operate the certified hardware functionality.

Documentation: the corresponding revision-specific
design, assembly, operation and modification material.

Historical V1 and V2 revisions and the ongoing V2.5
through-hole redesign are outside this proposed
certification scope.

## Licence declarations

- Hardware design: CERN-OHL-S-2.0.
- Original firmware and software: GPL-3.0-or-later.
- Authorised original documentation: CC BY-SA 4.0.
- Third-party material: applicable individual terms.
- Branding and certification marks: separate rights.

See [LICENSING.md](LICENSING.md).

## Certification readiness matrix

| Requirement | Current evidence | Disposition |
| --- | --- | --- |
| Identifiable hardware revision | Existing V3.2 design | ESTABLISHED |
| Hardware licence policy | CERN-OHL-S-2.0 | ESTABLISHED |
| Required software licence policy | GPL-3.0-or-later | ESTABLISHED |
| Documentation licence policy | CC BY-SA 4.0 for authorised original material | ESTABLISHED |
| Native schematic and PCB design sources | Maintained KiCad project | PRESENT |
| Independent editable design source | Historical imported symbol dependency remains | OPEN |
| Exact BOM and sourcing information | Existing BOM; completeness review required | OPEN |
| Exact manufacturing package | Existing exports; final V3.2 correspondence review required | OPEN |
| Functional mechanical design source | Completeness and applicable rights require review | OPEN |
| Assembly and commissioning instructions | Existing documentation; completeness review required | OPEN |
| Firmware build and installation information | Maintained source and instructions | PRESENT |
| Authority to license controlled material | Provenance and third-party registers | OPEN |
| Public revision-specific source location | Final certification snapshot pending | OPEN |
| Certification declaration and registration | Not established in this audit | OPEN |

A PRESENT disposition establishes the existence of
material, not complete reproduction qualification.

An ESTABLISHED licence policy does not independently
establish ownership or permission for every included file.

## Certification preparation gates

- [ ] Select the exact V3.2 certification source revision.
- [ ] Verify native schematic and PCB editing.
- [ ] Resolve required custom symbol and footprint sources.
- [ ] Verify functional mechanical source availability.
- [ ] Reconcile the BOM against the released design.
- [ ] Verify manufacturing outputs against that design.
- [ ] Verify assembly and commissioning documentation.
- [ ] Verify required firmware and software source access.
- [ ] Resolve applicable provenance and licensing questions.
- [ ] Publish the revision-specific source documentation.
- [ ] Complete the maintainer's certification declaration.
- [ ] Obtain and verify the official registration identifier.

Do not use the OSHWA certification mark or claim
certification before the applicable registration and
mark-use requirements have been met.

## Separate engineering qualification

Hardware openness and engineering readiness are separate.

The final audit's legacy V2 electrical restrictions
and the V2.5 DRC non-regression findings remain
documented in their applicable hardware scope.

They are not automatically findings against V3.2.

The V3.2 design requires its own engineering assessment.
Certification would not establish regulatory compliance,
electrical safety or scientific validation.

See [Hardware known limitations](Hardware/KNOWN_LIMITATIONS.md).

## Official references

- OSHWA certification requirements:
  https://certification.oshwa.org/requirements.html
- Open Source Hardware Definition:
  https://oshwa.org/resources/open-source-hardware-definition/
- Documentation requirements:
  https://certification.oshwa.org/process/documentation.html
- Software requirements:
  https://certification.oshwa.org/process/software.html
- Hardware sharing best practices:
  https://oshwa.org/resources/sharing-best-practices/
- Certification mark usage:
  https://certification.oshwa.org/mark-usage.html
