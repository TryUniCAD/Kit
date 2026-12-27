# Training custody location precheck

This offline command compares an explicitly supplied training-only custody inventory with the freeze selection and configuration for `IndependentRules.py freeze` at `5f23e121926e6915d2e0801024ef7b7d2a641dc5`. It prints one local JSON result. `locations_matched` exits `0`, `held` exits `3`, and command-line syntax errors exit `2`.

For a new baseline tied to this inventory, continue with [the inventory-linked freeze](InventoryLinkedFreeze.md).

## Run

From the independent research tools directory, use Python 3.14 and the custodian's separately retained digest of the exact inventory bytes. Supply absolute local paths. On Windows the tool accepts fixed local drives and refuses redirects, reserved paths, and linked files.

```powershell
python -I -B "./TrainingScopePrecheck.py" `
  --inventory $InventoryPath --inventory-sha256 $CustodianInventorySha256 `
  --selection $FreezeSelectionPath --evidence-dir $ExistingEvidenceDirectory
```

`--selection` points to the pinned producer's original wrapper with `supervisor`, `runner`, and `exposure_roots`. `--evidence-dir` corresponds to the positional evidence directory passed to `IndependentRules.py`. The command checks the exact `Exposure.sqlite3` location in that directory.

## Inventory contract

The inventory is a JSON object with the following fields. A path in an object key or list is an exact absolute local path. File pins use lowercase 64-digit SHA-256 values. Checkout revisions use lowercase 40-digit Git commit IDs.

| Field | Custodian supplies |
| --- | --- |
| `version`, `producer_revision`, `training_only` | `1`, the full producer revision above, and `true` |
| `provenance`, `recovery_inventory_sha256` | A nonempty reference to the custody provenance and the independently retained recovery-point inventory fingerprint |
| `files` | An object mapping each exact file to its SHA-256 pin. Include the selection, supervisor, adjacent `Status.json` and `FieldCycle.json`, registered worker configs, applicable progress and parent files, enumerated receipts, `Exposure.sqlite3`, and the named cohort files below |
| `directories` | An array of exact directories. Include the evidence directory, each registered worker's receipts directory, each cohort run, available `NativeCheckpoints` roots, and controller `Store` and `Store/objects` directories for replay sources |
| `checkouts` | An object mapping runner, capture, field reader, registered worker and common SDK checkout locations to their declared revisions |
| `report_roots` | An object keyed by registered worker. Each array must equal the union of the shared field output, that worker's output, configured `prior_challenges`, `experiments`, `controls`, the parent directory of each configured `inputs` value, and supplemental roots in the freeze selection |
| `scope.status_sha256` | The snapshot digest the custody projection describes. It must match both the supervisor setting and the declared pin for adjacent `Status.json` |
| `scope.registered_workers` | The custodian's worker-name projection of the producer's rule registry. Include only workers represented in that registry |
| `scope.receipt_files` | An object keyed by registered worker, with arrays of explicitly inventoried top-level receipt JSON paths from the configured receipts directories. Include each `Enabled.json` |
| `scope.capture_checkouts` | The capture checkout paths and revisions identified by the custodian for the retained training scope |
| `scope.cohorts` | An object keyed by exact run directory. Each value has `authoring_plan_sha256` and boolean `replay_sources`. Include the plan and available catalogue result in `files`. Where replay sources are required, include `CatalogueResult.json`, `Store/ledger.sqlite3`, and the controller directories. Include the `NativeCheckpoints` root when present |

Supply the `scope` fields as a reviewed path-only projection. Keep case identities and case contents out of the inventory. When the supervisor has a tangent registration, include its pinned receipt and the corresponding configured worker. The precheck checks shared SDK declarations and rejects conflicting worker/config digests, duplicate entries, duplicate cohort basenames, and nested or aliased report roots. A shared report root can appear once in each applicable worker's list.

## Verification boundary

The command reads and hashes only the inventory, selection, supervisor, field-cycle configuration and registered worker configurations. It uses filesystem metadata for exact declared or producer-derived locations, including optional fixed filenames. It does not enumerate report, receipt or checkpoint directories, read case or status contents, open the exposure database, inspect controller receipts or objects, invoke Git, or run the freeze. Configuration inputs should stay stable while it runs.

The result confirms coverage of the supplied projection at the named locations. The custodian remains responsible for complete historical exposure, receipt and receipt-roster provenance, trusted recovery state and later-exposure reconciliation. Checkout revisions, the recovery fingerprint and pins for files whose contents are outside this precheck remain declarations. A matching result establishes neither native validation nor permission to access cases or run a freeze. `FrozenReadiness.py` handles an existing frozen baseline and verification snapshot, which is a later stage.

## Synthetic process smoke

```powershell
python -I -B "./CheckTrainingScope.py"
```

The smoke runs the direct CLI and subprocesses with an audit hook restricting file opens to fixture configuration and forbidding directory enumeration, subprocess launch, SQLite access, and socket connections from within the precheck. It exercises missing, extra, duplicate, nested and absent roots, incorrect worker and SDK declarations, altered pins, hard links and the owner stop marker. The scratch fixtures are synthetic and removed on exit. Verified on Windows with Python 3.14.6.

The Windows smoke exposed a difference between the handle-based `fstat` change timestamp and path-based `lstat` for an unchanged synthetic file. The configuration reader compares identity, size and modification time between the two APIs and uses the full timestamp within each API. The expected content digest is checked after the read.

Source checked at the pinned revision: `IndependentRules.py`, `FreezeRules.py`, `FrozenReadiness.py`, `TrainingTokens.py`, `RuleRoster.py`, `ResearchRules.py`, `ReplayRetained.py`, and `RetainedCycle.py` under `re/automation/InferenceGrid/Authoring/`. The JSON duplicate-key and nonfinite-value checks follow the producer's `FrozenReadiness.py` metadata reader.

See [Windows file timestamps](../../../../../../Gotchas/Research/Automation/WindowsFileStampComparison.md).

A training projection must name at least one cohort. For each collision proof, include the request in the parent directory under `Challenges/<proof name before first dot>/ProgressCaptureRequest.json`. The process exercise rejected an empty projection and a missing challenge request, then accepted the complete synthetic location set.

This pre-freeze check cannot identify a supplemental root omitted from both declarations. The training roster is supplied by the custodian. Check the completed validation snapshot separately with [frozen readiness](FrozenRuleReadiness.md).

The field cycle and registered workers must use one SDK checkout and revision. The synthetic process smoke rejected a separate field checkout at the same revision as the workers.
