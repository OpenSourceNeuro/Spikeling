# Transactional updater: qualification and recovery

!!! warning "Production activation candidate, not yet a qualified stable release"
    The development candidate enables `PRODUCTION_INSTALLATION_ENABLED = True` for native Windows x86-64 frozen applications only. The published qualification pre-release `v3.2.1-rc.1` retains the disabled gate. The revised CI, tagged publication and scoped production HTTPS update have passed; gate-enabled frozen CI and a normal, unscoped stable HTTPS update remain to be qualified. Routine users should follow [manual update](../quickstart/install-gui.md#manual-update) until an approved stable build is available. Linux, macOS, Windows ARM64 and emulated x86-64 installation remain manual.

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

### G2e release and production activation record

Evidence recorded on 5 December 2026. CI outcomes and release metadata were inspected remotely; local runtime and transaction acceptance are operator-reported. These results refer to distinct source identities and must not be interpreted as a full regression of a future stable release.

| Programme | Source / distribution | Observed result |
| --- | --- | --- |
| Integrated source | `060224d` | Integrated regression reported passed; local and remote aligned |
| Artifact-only CI | [`#112`](https://github.com/OpenSourceNeuro/Spikeling/actions/runs/47515474341), `266645a` | macOS ARM64, Linux x86-64 and Windows x86-64 builds; publication skipped; 16 frozen recovery tests passed |
| Downloaded artifact integrity | `dev-112` | Outer artifact SHA-256 and all four binary digests matched; independent package validation passed |
| Deterministic manifest | `8ca0547` | Ordering corrected; four checksum entries previously confirmed semantically equivalent on Windows and Linux |
| Native Windows runtime | CI #112, embedded `v3.2.0` | 19/19 manual checks; final transaction state `NONE` |
| Tagged qualification publication | [`#113`](https://github.com/OpenSourceNeuro/Spikeling/actions/runs/47524731804), `d045030`, [`v3.2.1-rc.1`](https://github.com/OpenSourceNeuro/Spikeling/releases/tag/v3.2.1-rc.1) | 10/10 publication checks; 16 frozen recovery tests passed; all five assets published as pre-release |
| Scoped production HTTPS installation | CI #112 to `v3.2.1-rc.1` | 15/15 operator-reported; `COMMITTED`, CSV and metadata preserved byte-for-byte, ordinary restart archived the transaction |
| Gate-enabled source updater regression | Local candidate based on `8ca0547` | 717 passed, 5 skipped, 31 modules, 66.03 s; exit 0 |

The five updater skips concern unavailable directory symlinks or Windows symlink creation permissions. The Windows archive used for the HTTPS test has published size 173,833,307 bytes and SHA-256 `f17925df9d88a809afd2aa8ef7b97fa34722a8cbc040a8db83e23e87622880c9`. The source and target both had the production gate disabled; the exact-directory/exact-tag override authorised the test. The local repeat of the CI recovery suite and the post-correction local byte-identical manifest comparison were not supplied as console evidence; do not count them as independently observed passes. Linux XCB/PyQtGraph startup passed in CI, but complete native frozen Linux and macOS runtime acceptance is outstanding.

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

Before approving a stable gate-enabled release, run the final artifact-only CI build, verify the downloaded assets and native Windows runtime, and confirm the ordinary production policy with both qualification variables absent. A newer stable release is required for the final unscoped HTTPS installation test; document its actual publication and transaction evidence separately. The existing pre-release is not that stable target. Maintain manual installation for unqualified platforms, including Windows ARM64 and emulated x86-64. Signing/notarisation, history retention policy, and native behaviour for a live unresponsive replacement remain outstanding. Review any later production gate change separately with new build evidence.
