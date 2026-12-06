# Binary redistribution and corresponding source

## Status

**REVIEW_REQUIRED — new binary publication is blocked.**

This document records the remaining release obligations.
It is not a legal opinion, complete software bill of materials
or assertion of redistribution compliance.

The project licence policy is defined in [LICENSING.md](LICENSING.md).
See also [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md),
[PROVENANCE.md](PROVENANCE.md) and [AUTHORS.md](AUTHORS.md).

## Qualification scope

The historical Windows FA8 binaries were built from
`9c70f1488e2e195d8332d10ce33a7cd6fc7e884f`.

FA11 identified 302 native-library entries in the desktop
executable and 58 in the independent recovery executable.
All 360 entries matched installed files byte-for-byte.

This establishes file provenance within that inspected
scope. It does not establish redistribution permission,
complete package ownership or corresponding-source compliance.

The final release binaries must be assessed independently.

## First-party notices

All four maintained PyInstaller specifications collect seven
project legal resources into the executable.

The desktop About page provides offline access to this
collection. The independent recovery executable exposes
the same records through `--licenses`.

These records are not a complete third-party notice bundle.
Their presence must be checked in the final frozen binaries.

## Build-time redistribution inventory

The packaging specifications support the
`SPIKELING_REDISTRIBUTION_DIR` environment variable.

When enabled, the shared inventory mechanism records
PyInstaller collection inputs, installed package ownership,
versions, hashes and candidate notices.

The CI workflow enables this mechanism for Windows, Linux,
macOS and the independent Windows recovery helper.

Inventory JSON files are retained as review artifacts.
Raw candidate notice files are not included in the public
application archives by this mechanism.

Collection inventories are not post-build binary inventories.
Unattributed or unavailable collection inputs require review.

## Component review register

| Component | Required evidence | Status |
| --- | --- | --- |
| Spikeling software | Exact release source and build scripts; applicable notices | OPEN |
| Qt and PySide6 | Exact versions, applicable GPL or other grants, third-party notices and corresponding source | OPEN |
| Qt Virtual Keyboard | Module-specific terms or qualified removal | OPEN |
| NumPy and SciPy | Wheel notices, bundled BLAS and other native component terms | OPEN |
| pandas and PyQtGraph | Applicable original and bundled-resource notices | OPEN |
| PyInstaller | Applicable licence and bootloader exception | OPEN |
| CPython | Applicable runtime licence and attribution | OPEN |
| OpenSSL and other native libraries | Complete original notices and applicable additional terms | OPEN |
| XZ/liblzma | Complete referenced licence texts | OPEN |
| Microsoft runtime | Applicable redistribution grant for the actual files | OPEN |
| Alcarin Tengwar | Original OFL notice and final frozen inclusion | OPEN |
| GECI previews and other artwork | Applicable provenance and redistribution permissions | OPEN |

The component register is a minimum review scope, not an
exhaustive list of the final distributed components.

## Corresponding source

For every GPL-covered release, identify the exact source
revision and all applicable corresponding-source material,
including required build and installation scripts.

Determine the applicable obligations for linked or bundled
GPL-covered dependencies and any relevant exceptions.

Provide clear release-specific instructions for obtaining
the required corresponding source at no additional charge
under the applicable distribution provisions.

A link to a moving repository branch is not a complete
corresponding-source arrangement.

Do not describe source availability as established until
the actual required files and access mechanisms are verified.

## Pre-publication acceptance

Before publishing new executables:

- [ ] Freeze the release source revision.
- [ ] Qualify the desktop builds on their target platforms.
- [ ] Qualify the independent recovery executable.
- [ ] Retain the actual final binary inventories and hashes.
- [ ] Resolve the origin of all relevant distributed components.
- [ ] Review applicable licence grants and redistribution terms.
- [ ] Prepare the complete reviewed licence and notice bundle.
- [ ] Resolve scientific and graphical asset permissions.
- [ ] Verify corresponding-source availability and instructions.
- [ ] Verify user-accessible legal information in frozen builds.
- [ ] Verify existing updater compatibility.
- [ ] Review and approve the release-specific compliance evidence.

The automatic publication stop in the current workflow must
remain in place until an appropriate reviewed publication
procedure or release gate replaces it.

Development build artifacts are also distributions when
made accessible to other parties. Do not treat development,
test or prerelease labels as exemptions from applicable
licence obligations. Control access to unreviewed binaries.

## Primary licence references

- GNU GPL version 3:
  https://www.gnu.org/licenses/gpl-3.0.html
- GNU licence FAQ:
  https://www.gnu.org/licenses/gpl-faq.html
- Qt licensing:
  https://doc.qt.io/qt-6/licensing.html
- Qt third-party component licences:
  https://doc.qt.io/qt-6/licenses-used-in-qt.html
- Microsoft Visual C++ redistribution:
  https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files

Use the terms and source material applicable to the exact
distributed versions, not merely the latest online versions.

## Existing releases

Earlier release assets and their checksum manifests must
not be silently replaced or retagged.

The current review does not certify earlier distributions.
Any remediation of earlier releases requires a separate
documented assessment.
