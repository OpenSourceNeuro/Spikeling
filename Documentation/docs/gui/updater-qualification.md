# Transactional updater: qualification and recovery

!!! warning "Production installation is disabled"
    The G2d development implementation has passed native Windows frozen qualification, including successive updates and independent recovery. `PRODUCTION_INSTALLATION_ENABLED = False` remains in effect. Routine users should follow [manual update](../quickstart/install-gui.md#manual-update). Linux, macOS and ARM64 automatic installation, production HTTPS archive installation and revised release CI are not qualified.

## Acceptance record

The following results are operator-reported for the G2d development working tree based on `c735ae7`, not a released binary or a clean committed source identity. The final full source regression was reported on 5 December 2026 after correction of three obsolete recording-destination test mocks.

| Programme | Observed result |
| --- | --- |
| Final full GUI regression | 1,087 passed, 10 skipped, 114 subtests passed; exit 0 |
| Scientific recording acceptance | 25/25 |
| Dual frozen application builds | 12/12 |
| Successful frozen update | 12/12 |
| Failed update and rollback | 13/13 |
| Interrupted installation recovery | 10/10 |
| Production application qualification (discovery, disabled gate, recovery and scientific checks) | 16/16 |
| Recurring frozen update and archival | 14/14 |
| Independent frozen recovery/process-death tests | 16/16 |

Six source tests were skipped for Windows symbolic-link permissions and four for unavailable external tutorial installers. They are not passes. The recurring qualification used disposable loopback releases v3.2.0 → v3.2.1 → v3.2.2, with two distinct committed histories retained byte-for-byte, no manual recovery intervention and preserved fixture data. These are test versions, not an announcement of published releases. The final full regression preceded the catalogue-only synchronisation; native compilation and audit of the 54 new natural-language translations passed subsequently. Full localisation coverage and the nine incremental Tengwar messages remain deferred.

## Safety model

See [Packaging](packaging.md#application-updates-and-installation-lifecycle) for archive compatibility, bounds, fail-closed checksum verification, data merge and transaction stages. Keep a separate backup of complete scientific recordings and user data. The manifest checks integrity against release metadata, not an independent publisher signature. The replacement's authenticated startup acknowledgement is a GUI health check, not scientific validation or firmware compatibility evidence.

Existing recording namespaces are entirely protected from payload publication. Other managed data directories are add-only, including tutorials. Existing experimental and tutorial files are not overwritten. Rollback restores the executable; new data already merged may remain. Hard-link support, writable directories and cooperating instances are required. No forced termination of a live unconfirmed replacement is performed.

## Maintainer qualification

Use disposable writable installations only, with distinct source and target versions, independently built frozen executables, verified archives and synthetic fixture recordings. Record source identity (including uncommitted changes), dependency versions, actual architecture, archive digests, before/after inventories and terminal journal evidence. Older binaries need not cooperate with installation leases. Do not use qualification variables on teaching or research installations.

The environment override requires both `SPIKELING_UPDATE_QUALIFY_DIR` (absolute installation path) and `SPIKELING_UPDATE_QUALIFY_TAG` (exact candidate tag). Source mode is excluded. Loopback HTTP qualification used specially prepared disposable builds; setting a port on a production binary does not turn it into such a test build. Never invoke the update worker manually. Clear qualification environment variables after the test. The scope override is not a security boundary.

| Scenario | Required behaviour |
| --- | --- |
| Missing/invalid manifest, ambiguous asset or incompatible architecture | No automatic installation |
| Interrupted transfer, unsafe ZIP or insufficient space | No unsafe executable replacement |
| Failed save, pending asynchronous session or unfinalised voltage protocol | No shutdown authorisation |
| Busy installation or worker lease | No conflicting mutation |
| Recording payload or existing file conflict | Preserve recording namespace and existing data |
| Successful authenticated replacement | `COMMITTED` after stability and integrity checks |
| Replacement exits before confirmation | Verified rollback where safe; retain evidence |
| Replacement remains alive without confirmation | Recovery required; no forced termination |
| Unknown executable, corrupt backup or ambiguous journal | Refuse unsafe restoration |
| Next ordinary start after valid committed/rolled-back transaction | Archive exact history; permit subsequent preparation |

## Recovery and evidence

The hidden `.spikeling_update/` directory can contain downloads, staging, `update.lock/`, archived `transaction-<id>/` directories and persistent `instance.lock` and `worker.lock` sentinels. Do not delete the sentinels or remove locks based on age. Preserve the entire workspace, including `transaction.json`, `data-inventory.json`, `data-merge.jsonl`, `activation.jsonl`, backups and `worker.claim/` diagnostics when present. Journal fields and low-level diagnostics remain in English for reproducibility.

After an update, leave the replacement running until the journal reaches `COMMITTED`. `ACTIVATED` is not a terminal success state. Once committed, close the GUI normally and ensure all application/worker processes have exited before ordinary restart. A busy-instance error after window closure may indicate that the frozen parent or child is still terminating; do not delete lock files. On the next ordinary launch, a valid `COMMITTED` or `ROLLED_BACK` transaction is archived after verifying the installed executable and backup digests under both leases. If archival fails, history is retained and a subsequent update remains blocked. Unresolved transactions are not automatically repaired. There is no automatic history reclamation.

### Independent Windows recovery

The revised release contract includes `Spikeling-Recovery-<version>-Windows-<arch>.exe` separately from the GUI ZIP. Obtain the recovery binary for the matching installation/architecture from the approved release and verify its exact SHA-256 entry. Keep it outside the affected installation. Do not run mutation commands while any application or worker is active. The standalone utility does not depend on launching the potentially damaged GUI executable.

For example, from PowerShell, substitute the actual verified recovery executable and absolute installation directory:

```powershell
$recovery = 'C:\Recovery\Spikeling-Recovery.exe'
$install = 'C:\Spikeling-Qualification\affected'
& $recovery --help
& $recovery --install-dir $install status
```

Use the reported transaction ID and suggested action; consult `--help` before a mutation. Supported recovery actions include `archive`, `abandon`, `abandon-worker`, `abandon-merge` and `recover-activation` (independent process required for executable restoration). Mutations require the matching ID and explicit `--confirm`. They recheck journal, filesystem identity and leases, and may refuse unsafe recovery. Status is advisory, not a guarantee of recoverability. Never force a recovery action by modifying the journal, backup or authentication markers. If no action can safely complete, retain the affected directory and use a separately backed-up installation; seek maintainer assistance.

The installed GUI's `--update-recovery status` interface remains available where it can launch, but it cannot restore its own executable in place. Prefer the independent utility for offline recovery. A terminal archive operation is not a deletion or disk cleanup.

## Localisation maintenance

The `GitHubPage` context owns the literal updater messages. From the GUI directory, `python tools/updater_catalogues.py audit` checks all six natural-language catalogues; the latest audit reported 63 messages and no unresolved entries. Nine recording acknowledgement messages were also synchronised in six languages (54 translations). Preserve TS/QM pairs and existing approved translations. General German/Portuguese completion, other catalogue reconciliation and nine Tengwar segments are deferred. For Tengwar use `tools/tengwar_incremental.py export`, `validate`, `build` with verified Tecendil output in Quenya mode and Alcarin mapping, preserving the previous catalogue. Early recovery/instance-lock dialogs and technical journal diagnostics remain English.

## Remaining release gates

Before controlled production activation, qualify the revised artifact-only multiplatform workflow and complete production HTTPS archive installation, review the intended publication path and run appropriate native smoke tests on the candidate. Live publication remains unqualified. Maintain manual installation for unqualified platforms, including Windows ARM64 and emulated x86-64. Signing/notarisation, history retention policy, and native behaviour for a live unresponsive replacement remain outstanding. Record any later production gate change as a separate reviewed change with new build evidence.
