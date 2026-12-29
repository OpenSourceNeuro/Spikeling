# Spikeling hardware certification readiness

## Status

**Certification is deferred. No revision has been selected for submission.** Use this checklist when the maintainer identifies a future design and its precise scope.

V2.5 is the through-hole design in development. It has never been manufactured, sold or used and will have no battery circuit. The archived V2.5 firmware is an earlier development snapshot. V3.2 is a documented reference design with a known battery-circuit defect. V3.3 is a separate development effort to correct that circuit.

For the [V3.2 editable source](../Hardware/Spikeling_V3/PCB/V3.2/), retain the project libraries, individual component notices and design attribution. The [known limitations](../Hardware/KNOWN_LIMITATIONS.md) apply even when a project opens correctly.

## Proposed certification scope

Record the selected board revision, project commit, product configuration, applicable enclosure, required firmware, host software and documentation together. Identify which functions depend on each component and list exclusions with reasons. V3.2 is a documented reference only. The portable [V3.2 release](https://github.com/OpenSourceNeuro/Spikeling-Distribution/releases/tag/pcb-v3.2-source-r1) resolves the imported library dependency for that PCB selection. It establishes no readiness result for a different revision or a complete product. V3.3 development carries no automatic certification designation.

## Licence declarations

The following defaults cover the original material identified in the [licence policy](LICENSING.md). Record the applicable exceptions and inherited terms for each selected part.

- Hardware design: CERN-OHL-S-2.0.
- Original firmware and software: GPL-3.0-or-later.
- Authorised original documentation: CC BY-SA 4.0.
- Third-party material: applicable individual terms.
- Branding and certification marks: separate rights.

## Certification readiness matrix

Reassess each row at the chosen commit. Record the reviewer, date, exact file or URL and outcome. For any inapplicable item, explain the exclusion. Keep each open question visible until it has a documented resolution.

| Review item | Evidence to record for the chosen revision | Starting position |
| --- | --- | --- |
| Hardware identity | Board marking, product configuration, revision, commit and scope boundaries | Awaiting selection |
| Design licence | Applicable design-specific terms and modification notices | Project policy recorded |
| Required software | Terms and source availability for each required program | Component review due |
| Documentation | Rights in the selected instructions, figures and examples | Scoped policy recorded |
| Native schematic and layout | Editable project with a versioned identity and original design files | V3.2 precedent only |
| Independent editing | Local symbols, footprints, library tables, portable references and applicable dependencies | Verify again |
| BOM and sourcing | Revision-matched values, identifiers, substitutions and population options | Open |
| Manufacturing information | Trace exports and tool settings to the selected native design | Open |
| Functional mechanics | Editable cover, enclosure, cut files and necessary fonts or replacements with notices | Open |
| Assembly and commissioning | Revision-specific assembly, setup, operation and modification instructions | Open |
| Firmware and host software | Matching editable source, toolchain, build, installation and recovery instructions | Open |
| Authority and attribution | Resolve each inherited portion and contribution against the [provenance register](PROVENANCE.md) | Open |
| Durable source location | Public versioned source, stable access, notices and recipient delivery information | Open for complete device |
| Application and registration | Approved declaration, registration record and identifier for this scope | Deferred |

## Certification preparation gates

- [ ] Select the exact hardware revision and freeze its source identity and scope.
- [ ] Verify native schematic and PCB editing with the supplied library sources.
- [ ] Resolve every custom symbol, footprint and functional mechanical dependency.
- [ ] Match the BOM and manufacturing exports to the frozen design.
- [ ] Check the assembly, commissioning and modification instructions against that revision.
- [ ] Verify access to required firmware and software, matching build inputs and notices.
- [ ] Resolve outstanding provenance and component-specific permissions.
- [ ] Make the approved revision-specific material accessible at a durable public source location and verify recipient access.
- [ ] Obtain separate maintainer approval for the declaration and submission.
- [ ] Verify official registration, the assigned identifier and the permitted scope before using any mark.

## Separate engineering qualification

Keep the original V2 electrical restrictions and historical V2.5 design-rule comparisons tied to the exact configurations assessed. The V3.2 battery defect remains a separate engineering issue. Each future design needs its own assessment of power, mechanical fit, assembly, operation and safety. Certification cannot substitute for engineering validation, scientific validation, regulatory review or manufacturing approval.

See [source delivery](REDISTRIBUTION.md#version-specific-delivery) and [hardware limitations](../Hardware/KNOWN_LIMITATIONS.md).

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
