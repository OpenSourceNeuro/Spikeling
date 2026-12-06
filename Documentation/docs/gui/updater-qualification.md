# Transactional updater: qualification and recovery

!!! note "Native Windows x86-64 production qualification complete"
    Stable [v3.2.1](https://github.com/OpenSourceNeuro/Spikeling/releases/tag/v3.2.1) enables user-confirmed automatic installation for native Windows x86-64 frozen applications only. The final unscoped update from CI #114 (embedded v3.2.0) to v3.2.1 passed all 15 acceptance criteria on 5 December 2026. The earlier qualification pre-release v3.2.1-rc.1 retains its disabled gate. Use [manual update](../quickstart/install-gui.md#manual-update) for older gate-disabled builds, unsupported platforms or ineligible releases. Linux, macOS, Windows ARM64 and emulated x86-64 installation remain manual.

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

Evidence recorded on 5 December 2026. CI outcomes and release metadata were inspected remotely; local runtime and transaction acceptance are operator-reported. These results refer to distinct source identities and must not be interpreted as a full regression of every published platform binary.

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
| Gate activation and documentation | `bb2eb8a`, `92f0353` | Production switch enabled; nine intended files committed; dev_max synchronised |
| Gate-enabled artifact-only CI | [#114](https://github.com/OpenSourceNeuro/Spikeling/actions/runs/47528513872), `92f0353` | Three platform builds and assembly passed, publication skipped; 16 frozen recovery tests passed in 22.37 s |
| Gate-enabled Windows runtime | CI #114, embedded `v3.2.0` | 10/10 operator-reported, including rejection of older stable and newer pre-release targets without overrides |
| Stable release publication | [#116](https://github.com/OpenSourceNeuro/Spikeling/actions/runs/47535688881), `3df5bc5`, [v3.2.1](https://github.com/OpenSourceNeuro/Spikeling/releases/tag/v3.2.1) | Five jobs passed; 16 frozen recovery tests passed in 19.13 s; all five expected assets uploaded; latest stable designation verified |
| Unscoped production HTTPS installation | CI #114 to v3.2.1 | 15/15 operator-reported, no qualification variables; COMMITTED; recordings preserved byte-for-byte; ordinary restart archived the transaction |

The five updater skips concern unavailable directory symlinks or Windows symlink creation permissions. The Windows archive used for the earlier scoped HTTPS test has published size 173,833,307 bytes and SHA-256 `f17925df9d88a809afd2aa8ef7b97fa34722a8cbc040a8db83e23e87622880c9`. For that scoped test, the source and target both had the production gate disabled; the exact-directory/exact-tag override authorised the test. The local repeat of the CI recovery suite and the post-correction local byte-identical manifest comparison were not supplied as console evidence; do not count them as independently observed passes. Linux XCB/PyQtGraph startup passed in CI, but complete native frozen Linux and macOS runtime acceptance is outstanding.

### Final production evidence

The stable Windows archive `Spikeling-v3.2.1-Windows-x86_64.zip` has published size 173,833,248 bytes and SHA-256 `eb4c6dc010dd336ff0712c3b1e887e2ab672d71494152c86be3b6df98154b900`. The tagged source differs from CI #114 only in version and release-date metadata. The operator supplied the source executable and recording baseline hashes, recovery state NONE and confirmation that both qualification variables were absent. All S1–S15 acceptance items were subsequently reported PASS, including published archive digest, COMMITTED transaction, original recording and metadata hashes, scientific functionality and archival. The final transaction ID, journal digest, worker/activation logs and installed/backup executable hashes were not supplied separately; the 15/15 outcome is operator-reported rather than independent inspection of those local files. The CI #114 local artifact digest and regenerated manifest comparison were likewise not supplied as console evidence. The final version-metadata source regression output was not supplied separately. The latest full GUI regression predates the final gate change; the 717-test updater regression is the reported gate-enabled source regression, not a new complete GUI run.

The development documentation validation run [#68](https://github.com/OpenSourceNeuro/Spikeling/actions/runs/47528293078) passed its strict build and generated-site verification. Production Pages publication was skipped on dev_max; public documentation deployment is separate.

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

## Subsequent final-audit distribution checkpoint

The final audit qualified a local Windows development build
from source `9c70f14`, independently of the already published
stable v3.2.1 release.

The source updater regression passed 717 tests, with five
symbolic-link-related skips under the Windows test environment.
The packaged Windows application and separate recovery
executable passed the collection and archive checks.
Sixteen frozen recovery and process-death tests passed.

The operator subsequently reported acceptance of all 15
local frozen-application runtime checks, including portable
data access and application restart.

This was local Windows qualification, not a new public HTTPS
update or publication of a new release. No Linux or macOS
runtime qualification was performed during this stage.

The later FA9 localisation commit `54d761e` changes the
application source and compiled translation resources.
Final distribution executables and archive manifests must
therefore be rebuilt and qualified from the final release
source.

The previous public v3.2.1 qualification and its original
published assets remain historical records. Do not substitute
the corrected development binaries under the existing tag.

## Remaining release gates

The G2e Windows production acceptance programme is complete. Repeat appropriate release qualification for subsequent versions, retain evidence, and test any later gate changes separately. The successful update used a CI-produced v3.2.0 source and the public stable v3.2.1 target; it is not evidence that older published binaries support automatic migration. Maintain manual installation for unqualified platforms, including Windows ARM64 and emulated x86-64. Signing/notarisation, history retention policy, and native behaviour for a live unresponsive replacement remain outstanding. Review any later production gate change separately with new build evidence.
