# Compare a QualifiedRead receipt with an original part

Run `CheckOriginalQualifiedRead.py` from
`re/automation/InferenceGrid/Authoring/Independent` against the evidence formats
at `777d8b10b823879bee409d79693369d2cd846a26`.

Supply frozen exports of FieldBatch, the intake batch's Current and Ranking
records, the JoinFieldBatch output for those three exports, and the
QualifiedRead result. Use independently recorded SHA-256 pins for the five
files. Supply the known validation and frozen rule digests separately from the result.
FieldBatch records the coverage digest. The caller must establish the
validation-to-coverage association and provide the digest from that evidence.
Ranking carries no intake batch identifier. Preserve the actual Current
and Ranking pairing when exporting the records.

```powershell
python -B CheckOriginalQualifiedRead.py --field-batch FieldBatch.json --field-batch-sha256 FIELD_BATCH_PIN `
  --roster Current.json --roster-sha256 CURRENT_PIN --ranking Ranking.json --ranking-sha256 RANKING_PIN `
  --join-report JoinFieldBatch.json --join-report-sha256 JOIN_PIN `
  --receipt QualifiedRead.json --receipt-sha256 RECEIPT_PIN `
  --rule-sha256 KNOWN_RULE_PIN --validation-sha256 KNOWN_VALIDATION_PIN --output NewComparison.json
```

The command recomputes the [original part identity join](OriginalFieldIdentity.md)
and requires the supplied join report to agree throughout. The receipt must name
one matched original in the discovery or unregistered split. The receipt's baseline,
build and revision must match FieldBatch. Its source, slot and full field map must
match that source's FieldBatch row. Comparison keeps JSON types distinct inside
nested data, including integers, decimals and booleans. The ranking reader
revision is recorded separately from the FieldBatch verifier revision.

Each input must be a regular JSON file up to 16 MiB. The command refuses
incompatible schemas and reserved, absent, held, unavailable or ambiguous
source identities. Use an unused JSON output path on a filesystem that supports
hard links. The command stages a report and rechecks every pin before publication.

| Exit | Result |
| --- | --- |
| 3 | The pinned receipt matches the historical metadata exactly and the original's retry remains pending. |
| 2 | The comparison was refused. Any report already at the output path is preserved. |

The report contains historical identity checks and input pins. Source bytes,
source freshness, current qualification and retry eligibility remain unchecked.
Unseen validation and native acceptance remain unestablished. Capture authorization,
portable completeness and repair credit stay false. Keep the report private
because it includes original file names and source digests.

## Verification

Run the process smoke with `python -B CheckOriginalQualifiedReadSmoke.py`.
Windows Python 3.14.6 published two pending reports and refused 36 invalid
comparisons. It exercised the original JoinFieldBatch and the new comparison
command with synthetic JSON, including nested type changes, rounded values,
reserved sources, changed pins and an existing destination. The smoke used
synthetic source identities and did not open any CAD parts or evidence stores.
