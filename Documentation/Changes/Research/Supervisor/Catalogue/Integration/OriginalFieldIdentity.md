# Match field observations to original parts by hash

Run from `re/automation/InferenceGrid/Authoring/Independent`. Use a frozen export of the actual
`FieldBatch.py` report, `GapIntake.py`'s published `Current.json`, and the
`Ranking.json` from the batch named by that intake record. Supply independently
recorded SHA-256 pins for all three JSON files.

```powershell
python -B JoinFieldBatch.py --field-batch FieldBatch.json --field-batch-sha256 FIELD_BATCH_PIN `
  --roster Current.json --roster-sha256 CURRENT_PIN `
  --ranking Ranking.json --ranking-sha256 RANKING_PIN --output NewReport.json
```

`FieldBatch.py` emits an unversioned summary. Its `matched` rows use
`source`, `slot`, `checkpoint`, `fields`, and `native`. Its `held` rows use
`source`, `slot`, and `reason`. Intake `files` maps original relative names
to source digests. Ranking `parts` and `unavailable` are keyed by those same
digests. Successful intake reads name a staged copy as `<sha256>.SLDPRT`.
The adapter checks that filename convention for consistency. The join uses
only the complete source digest. It does not derive an original from a staged
filename, a recipe, a gap, a slot, or a field name. The FieldBatch verifier
`revision` and ranking `reader_revision` are recorded separately.

The adapter refuses missing source identities, duplicate source digests or JSON
keys, ambiguous names, inconsistent batch identifiers, stale ranked metadata,
unhashed intake holds, and mismatched reviewed-roster pins. Intake can collapse
multiple original names with identical bytes; this adapter refuses those
aliases because it cannot identify a unique original. The supported ranking
is the intake batch's ranking over staged copies. It checks that the two
source sets are identical across ranked and unavailable rows. It does not
accept a ranking over arbitrary original paths.

An original with a unique matched digest retains the batch slot, checkpoint,
native digest, and exact field names as historical metadata. Reserved or
unavailable originals get statuses without an attached FieldBatch match.
Absent originals and FieldBatch-only hashes remain explicit. Projected field
values stay in the input report. The output is staged on the destination
filesystem and linked to an unused name after rechecking all pinned inputs.

| Exit | Result |
| --- | --- |
| 0 | All originals have an exact metadata match and the batch has no holds or unqualified slots. |
| 3 | A diagnostic report was published with absent, reserved, unavailable, held, or unqualified evidence. |
| 2 | Refused input or publication. A pre-existing output is preserved. |

The adapter reads only the three explicitly named metadata files. Embedded
paths remain inert. The caller must establish that the exported ranking came
from the intake batch. The ranking carries no intake key, so matching source
sets cannot authenticate that pairing. The rechecks bind the supplied snapshots
to their pins. A consistently stale set of snapshots can still pass.
Current disk bytes, subsequent changes, exposure ownership and withdrawal
require separate evidence. This join establishes neither retry eligibility,
gap closure, unseen validation, source provenance nor native acceptance.

The `gaps_by_source` index includes only discovery and unregistered parts.
Every part's gap list must agree with the source membership in the ranked
groups. The usable list must match the splits. Each held slot needs at least
one matched observation in the batch, as required by the producer. A field and a gap sharing a source do not establish that the field
resolves the gap. `repair_credit` stays false.

Use an unused report destination supporting hard links. Each input must
be a regular JSON file up to 16 MiB. Keep the report private because it
contains original names, source hashes and hold reasons.

## Verification

A Windows Python 3.14 smoke produced six synthetic reports and rejected 25
invalid inputs, including a duplicate gap, a foreign source and missing gap
membership. The process smoke builds synthetic JSON on disk, invokes the adapter through
its CLI, and checks output content, exit codes, and absence of publication on
refusals. It does not invoke FieldBatch or access a source archive, target,
exposure store, vendor application, or live worker.
