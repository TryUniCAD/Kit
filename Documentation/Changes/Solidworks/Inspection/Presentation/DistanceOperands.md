# Withhold contradictory sketch point distances

The part reader checks length dimensions with two native point references
before profile matching. Conflicting handle classes, repeated points and
distances inconsistent with both projections and the direct length leave
the reference list empty. The parameter, native operands and spans remain
available for research. This check cannot prove the identity of a matching
pair or infer an axis. Explicit segment bindings follow their own reader.

## Replay

Run the following command against the paired supervisor output directories
for readers 1029f9d9cf and 6bd83506c0 with a fresh report path.

```sh
python -B re/automation/Acceptance/DistanceOperands/Compare.py PREVIOUS CURRENT NEW_REPORT
```

[Paired replay](../../../../../re/automation/Acceptance/DistanceOperands/Evidence.json)
matched 58 parts across independent reads. The comparison checked every
document field except the regenerated semantic digest on changed parts.
[Changes](../../../../../re/automation/Acceptance/DistanceOperands/Changes.json)
show 123 class conflicts and 45 further geometry conflicts in 23 parts.
295 point pairs stayed unchanged. Five assemblies replayed with 65 matching
component links. The missing turbo subassembly remains held. All 18,988
research findings remain open. No new native validation was performed.
