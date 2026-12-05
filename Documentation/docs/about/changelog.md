# **Changelog**

This changelog documents user-visible changes in Spikeling across hardware, firmware, and GUI releases.
It is organized to help educators and users keep experiments reproducible.

We follow a simple structure per release:

- **Added**: new features
- **Changed**: changes in behavior or defaults
- **Fixed**: bug fixes
- **Deprecated**: features planned for removal
- **Removed**: removed features
- **Security**: security-related changes

## **v3.2.1** — 5 December 2026

[Stable release](https://github.com/OpenSourceNeuro/Spikeling/releases/tag/v3.2.1). This entry records the updater and distribution changes; it is not an exhaustive inventory of all changes since v3.1.4.

### **Added**
- Transactional desktop updater with verified downloads, worker/owner handoff, startup confirmation, rollback and archived transaction history.
- Architecture-aware release packages, SHA-256 manifest and independent Windows recovery executable.
- Recording destination identity checks, complete CSV recording-set publication and explicit acknowledgement of failed extracellular sessions.

### **Changed**
- Release workflow assembles and verifies the complete platform asset set before tag-only draft publication; branch dispatch remains artifact-only.
- Update data merge is add-only, including tutorials; current and legacy recording namespaces are never populated by update payloads. New packages exclude all contents of `Data/Recordings/`.
- User-confirmed automatic installation enabled for native Windows x86-64 frozen applications with a newer compatible stable release and checksum manifest. Gate-enabled CI and the ordinary production HTTPS update from CI #114 to v3.2.1 passed. See [Updater qualification and recovery](../gui/updater-qualification.md).

### **Fixed**
- Update download/staging ownership, interrupted installation recovery and recording-aware shutdown guards.
- Release CI shell compatibility, immutable source checkouts and deterministic cross-platform manifest ordering.
- Localisation test fixtures updated for the recording destination contract; nine recording acknowledgement messages translated and compiled in all six natural-language catalogues.

### **Known limitations**
- Automatic installation on platforms other than native Windows x86-64 remains unsupported. Full native frozen Linux/macOS runtime acceptance, signing/notarisation, history retention policy and native behaviour for a live unresponsive replacement remain outstanding.
- General catalogue completion and incremental Tengwar updates are deferred.

## **v3.0.1**

### **Added**
- TODO: List major new features in the device, GUI, emulator, and imaging simulation.

### **Changed**
- TODO: Defaults or behavior changes (e.g., parameter ranges, data format changes, UI changes).

### **Fixed**
- TODO: High-impact bug fixes (e.g., plotting sync, recording issues, flashing reliability).
