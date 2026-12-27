# Check all frozen inputs before owner review

Run the [readiness check](FrozenRuleReadiness.md) with a separately retained digest for the complete [observation file](ExplicitPinObservations.md). Start in `re/automation/InferenceGrid/Authoring/Independent` with a trusted, standalone copy of the store and an unused report path.

```powershell
python -B IndependentRules.py $storeCopy --output $report readiness $baseline $snapshot --snapshot-sha256 $snapshotHash --immutable-copy --owner-mode --pin-observations $observations --pin-observations-sha256 $observationsHash
```

Include the independent backup digest with `--backup-sha256` for a WAL backup. Keep the report private. Supply observed hashes for all paths in both frozen maps. Never fill gaps by copying expected hashes from the freeze.

The owner check holds if the observation digest differs, a file is missing, a path is unexpected or any hash differs. Read `pin_observation_coverage` for the expected, supplied, covered, matching, missing and extra path counts. A report can show all expected paths matching and still reject an extra path. Snapshot metadata comparisons remain separate. The default mode allows partial observations.

Exit 0 means the supplied metadata passed. Exit 3 means the report contains outstanding issues. Neither grants authority to capture or verify a part. Preserve the independent custody record and verify current inputs, evidence ownership and disjointness before proceeding.

## Verification

Run `python -B CheckOwnerPinCoverage.py`. The Windows Python 3.14 exercise passed 18 synthetic cases and preserved 14 inputs. It covered complete, partial, excessive, changed and missing records, baseline failure, duplicate aliases and the default mode. No unseen cases were used.

[Issue an offline readiness receipt](OwnerReadinessReceipt.md) after collecting the independent digests.
