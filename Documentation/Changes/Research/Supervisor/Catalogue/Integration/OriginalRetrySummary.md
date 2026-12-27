# Original retry summary

Use this offline command to compare one or more QualifiedRead
receipts and two gap rankings.
It uses only pinned JSON metadata. Before and after rankings cover the same original
cohort and use their corresponding intake roster exports. Retain the join for the
before snapshot. Record pins independently, including the association between each
receipt's validation export and FieldBatch coverage.

## Run from the repository root

Supply the file paths and separately recorded lowercase SHA-256 digests.

```powershell
python -B re/automation/InferenceGrid/Authoring/Independent/SummarizeOriginalRetry.py `
  --join Join.json --join-sha256 JOIN_PIN `
  --field-batch FieldBatch.json --field-batch-sha256 FIELD_BATCH_PIN `
  --roster BeforeCurrent.json --roster-sha256 BEFORE_CURRENT_PIN `
  --before Before.json --before-sha256 BEFORE_PIN `
  --after-roster AfterCurrent.json --after-roster-sha256 AFTER_CURRENT_PIN `
  --after After.json --after-sha256 AFTER_PIN `
  --receipt SOURCE_SHA256 'expected/slot' QualifiedRead.json RECEIPT_PIN VALIDATION_PIN RULE_PIN `
  --output NewRetrySummary.json
```

Repeat the entire `--receipt SOURCE_SHA256 SLOT PATH RECEIPT_SHA256 VALIDATION_SHA256 RULE_SHA256`
argument for each original with an exact receipt. A source may appear once. Use the
same roster and pin in both roster arguments if both snapshots used that roster.
Each input must be a regular JSON file up to 16 MiB. Choose an unused JSON output in an
existing private directory on a filesystem that supports hard links. Input pins
are checked again before the report is published.

Exit **3** means the report was published and remains pending. Exit **2** means
input or publication was refused. An occupied destination is preserved.

## Read the report

- `originals` is keyed by source digest. Each entry binds a receipt to its exact
  slot and lists the source's before and after gap IDs, closures, movements,
  additions and any comparator refusal.
- `cohort_added_gaps` lists additions for every original, including changes that did not trigger a refusal. A moved gap can appear here.
- `cohort_regressions` lists every comparator refusal, including originals outside
  the receipt selection. `receipt_compared` identifies originals with an exact
  receipt. `cohort_ranking_counts` contains comparator totals for the entire cohort.

The report retains pins, original names, slot identities and ranking diagnostics.
It omits receipt field values, feature rows, embedded paths and evidence text.
It records historical metadata only. Source bytes, freshness, current qualification
and retry eligibility remain unchecked. Unseen validation and native acceptance
remain unestablished. Repair credit, capture authorization and portable completeness
are false. Keep the report private.

## Verification

Run `python -B re/automation/InferenceGrid/Authoring/Independent/SummarizeOriginalRetrySmoke.py` from the repository root.

Windows Python 3.14.6 passed the process smoke. The smoke
covered a multi-receipt run, deterministic output, decimal precision and signed
zero, a valid receipt for the wrong source, a wrong slot, a duplicate source, a
receipt pin mismatch, an occupied output and a regression on an unrelated original.
All fixtures were synthetic.
