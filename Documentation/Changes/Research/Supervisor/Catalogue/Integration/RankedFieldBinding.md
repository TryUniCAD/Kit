# Ranked field binding diagnostic

This offline diagnostic checks the consistency of one declared binding against frozen JSON metadata at Kit revision **777d8b10b823879bee409d79693369d2cd846a26**. The [original field join](OriginalFieldIdentity.md) establishes source identity alone.

## Run

Use the `re/automation/InferenceGrid/Authoring/Independent` directory.

Supply the intake roster, ranking, FieldBatch report, declared binding and separate endpoint record. Each input takes a byte SHA-256 pin from its custody record. Source paths and paths recorded in the frozen registry are inert.

~~~powershell
python -E -s -B .\CompareRankedField.py --source-sha256 $sourcePin --gap $gapId --roster Current.json --roster-sha256 $rosterPin --ranking Ranking.json --ranking-sha256 $rankingPin --field-batch FieldBatch.json --field-batch-sha256 $fieldBatchPin --binding Binding.json --binding-sha256 $bindingPin --evidence Evidence.json --evidence-sha256 $evidencePin
~~~

The binding retains the version 1 input shape. It pins the three producer snapshots, the exact source and gap, the ranked field and complete owner signature, the selected feature ID, the baseline and slot, the checkpoint and native observation digest, and the projected key, unit and value kind. Supply projected_field exactly when the selected numeric projection has a field member. The evidence_id selects a separate record.

The version 1 endpoint record has these members.

| Member | Required metadata |
| --- | --- |
| schema_version, contract_revision, evidence_id, basis | Integer 1, the full Kit revision above, the matching evidence ID, and a reference to the separately reviewed basis for the mapping. |
| ranked | source_sha256, ranking_sha256, gap, stage, field, owner and feature_id. The owner is the full ranked signature. |
| projected | field_batch_sha256, source_sha256, baseline, slot, checkpoint, native, key, worker, owner, operation, dimension, unit and value_kind. The dimension is null except for the resolved worker. |
| frozen_record | The frozen record whose canonical Records.digest is the FieldBatch baseline. It supplies the worker and exact key roster for the slot. |
| native_observation | The observation object whose canonical digest is the matched row’s native digest. It supplies the active named owner, operation shape and resolved dimension roster. |

The caller supplies the custody pins and the independently recorded mapping. A distinct file, a nonempty basis and matching hashes verify bytes and record structure. The provenance and authority of the mapping require review outside this command. See the [synthetic numeric endpoint record](Verification/numeric/evidence.json).

## Findings addressed

- **Feature and owner identity.** GapRanking.signature groups occurrences by type and other attributes. GapRanking publishes sorted feature IDs and a separate, capped list of diagnostic paths. The diagnostic checks the unique roster occurrence and compares the exact ID to the separately pinned endpoint. It resolves the projection worker through the frozen baseline. The switches worker derives the owner from field@owner. The resolved worker derives dimension and owner from dimension@owner. Other numeric workers use RecipeFeature. The pinned observation must contain one active matching feature and, for resolved keys, one matching numeric dimension.
- **Field and unit compatibility.** The producer requires a JSON boolean for switches and a finite number inside a value object for the numeric path. For a number, the effective field is the explicit field or the exact fallback key. Its suffix determines m, rad or 1. The declared unit and the projected unit must both satisfy that rule. A dimensional scalar cannot stand for an unresolved enum. The diagnostic refuses a missing extrusion direction because the available scalar and boolean projection schema supplies no supported mapping for that stage.
- **Stale groups.** GapRanking.ReadPart hashes stage, normalized reason, full owner, category and field when present. GapRanking.Rank publishes the first 16 hex characters. The diagnostic recomputes that ID with the canonical Records.digest encoding, including unescaped UTF-8. Replacing an owner and repinning the snapshots cannot preserve an obsolete gap ID.

These checks follow GapRanking.py, FieldBatch.py, QualifiedRead.py, CaseEvidence.py, FreezeRules.py and Records.py at the pinned revision. They establish historical metadata consistency only. Exit 0 emits binding_metadata_consistent with no numeric or boolean values. Exit 3 emits missing_input with the first failed boundary. Exit 2 is command-line misuse. Every JSON result marks correspondence unproven, names independent_ranked_value as missing, and gives zero repair credit.

## Synthetic verification

Run `python -B CheckRankedField.py` from the same directory. All 59 synthetic process cases passed on Windows with Python 3.14. A separate exercise repeated six earlier examples. All six matched by source digest and failed the binding check. The examples included a depth offered for a missing direction, a changed owner under a stale gap ID and a mismatched feature type.

The positive fixtures deliberately use different projected and observed values. A successful result describes metadata consistency only. Real feature correspondence, measurement agreement, unseen validation and original retries remain unverified.
