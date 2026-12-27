# Compare original rankings after a retry

Use `CompareOriginalRankings.py` to report changes between two saved gap
rankings for the same original parts. The command uses `GapRanking.Compare`
and a pinned [original field identity report](OriginalFieldIdentity.md).

## Before you start

Keep the original FieldBatch summary, intake roster (`Current.json`), and
`Ranking.json` used to produce the join. Keep the retry ranking and its
published intake roster. The caller must establish which intake batch
produced each ranking. Each ranking covers the same original filenames and
source digests and uses the same gap grouping rules.

Use only the discovery and unregistered splits. Supply independently
recorded SHA-256 pins for all six JSON inputs. If the retry used the same
intake roster, supply that file and pin in both roster arguments.

## Procedure

Run from `re/automation/InferenceGrid/Authoring/Independent`. Choose an unused
output path in an existing directory on a filesystem that supports hard links.

```powershell
python -B CompareOriginalRankings.py --join Join.json --join-sha256 JOIN_PIN `
  --field-batch FieldBatch.json --field-batch-sha256 FIELD_BATCH_PIN `
  --roster BeforeCurrent.json --roster-sha256 BEFORE_CURRENT_PIN `
  --before Before.json --before-sha256 BEFORE_PIN `
  --after-roster AfterCurrent.json --after-roster-sha256 AFTER_CURRENT_PIN `
  --after After.json --after-sha256 AFTER_PIN --output OriginalComparison.json
```

The command recomputes the join from its pinned producer inputs. The supplied
join must agree in full, including original filenames, matched checkpoints,
native digests, field names, and hold reasons. Each ranking's per-part gap
lists must agree with the ranked groups' source membership. Each source must
keep its split across both rankings. Ranked gap sources require a features
list and a non-null evidence list of strings.

A ranking with a reviewed-roster pin must match the pin in its intake roster.
When the reviewed-roster pin changes, the retry must have a distinct
[intake batch](../../../../../Gotchas/Research/Automation/ReviewedRosterIntakeBatch.md).
The report records both batch IDs, both reviewed-roster pins, and whether the
pin changed. A null reported pin means that the input pair has no reviewed pin.

## Read the report

Read `comparison.parts` by source hash. Each row gives the original name,
split, and historical field join status. The comparator reports closed, moved,
and added gaps. A stop with a different reason at the same stage, owner, and
field can be a movement. Documented regressions include missing features,
decreased coverage, weaker strict reads, and new faults that can hide evidence.
A refused part contributes zero closures. Read every part, including parts
with held or absent field metadata, before interpreting the aggregate counts.

| Exit | Result |
| ---- | ------ |
| 0    | The comparison was published with zero comparator refusals. |
| 3    | The comparison was published and at least one original has a comparator refusal. |
| 2    | Input or publication was refused. An existing output is preserved. |

The command verifies pinned metadata snapshots. Embedded paths remain inert.
The report leaves source freshness, retry eligibility, and current qualification
to their owning workflows. It gives zero repair credit. Sharing a source hash
does not establish that a field observation caused a ranking closure. The
report makes no unseen validation or native acceptance claim.

Each input must be a regular JSON file up to 16 MiB. The command checks the
pins again before publishing the report. Keep the report private because it
contains original names, source hashes and ranking details.

A closure can coexist with a new failure on the same part or on another original. Read added gaps and coverage changes alongside closures. The inherited movement check matches by stage, owner and field. Several old gaps can match one new gap. An existing fault group can also mask changes within that group.

## Verification

The synthetic process smoke passed under Windows Python 3.14.6. It generated
a join through `JoinFieldBatch.py` and ran `CompareOriginalRankings.py`
against that join with the actual comparator. It verified a closure, a
movement, four regression diagnostics, deterministic output, and a reviewed
roster transition. It verified refusal without output for each reserved split,
altered filenames and field metadata, null per-source evidence, mismatched
reviewed-roster pins, and changed pins with a reused intake batch.
The fixtures consist entirely of synthetic JSON.

```powershell
python -B CompareOriginalRankingsSmoke.py
```
