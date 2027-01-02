# Whole-part evidence and completion

Run `PipelineStatus.py` from `re/automation/InferenceGrid/Authoring/Independent` with Python 3.14.
The read-only command assesses one original SOLIDWORKS part and one generated part against [C1 through C11](../../../../Reference/Operations/CadSuccessCriteria.md).
It does not launch a CAD application, authorize a capture or promote a general capability.

```sh
python -B PipelineStatus.py --whole-part /review/Manifest.json --owner-sha256 "$OWNER_PIN" --revision "$KIT_COMMIT" --json
```

Save stdout with the immutable evidence directory. Exit 0 means the supplied evidence passed for that part.
Exit 3 means blocked. Inspect `blockers` and the per-criterion checks. Exit 1 indicates an invalid register or command failure and 2 means invalid arguments.
Add `--config /absolute/GapProgress.json` for current controller status. Read `whole_part` in the resulting JSON.
The controller must have a fresh, drained single-part intake matching the final ranking, file and reader revision.
A stopped, stale, held or cached queue cannot qualify. For multiple parts use the [part set manifest](PartSetEvidence.md). Ordinary status calls keep their existing conservative behavior.

## Independent review boundary

Obtain the manifest SHA-256 from the independent evidence owner through a trusted channel, separately from the evidence directory.
The digest binds the reviewed bytes. It cannot authenticate the person who supplied it or prove the origin of a recorded measurement.
Never compute a replacement pin from an unreviewed submission. The owner must check the underlying audits, process custody, rule coverage, options and tolerances before issuing the pin.
The report replays comparisons and checks references. It does not rerun source audits or the native application.

## Evidence layout

The manifest has `schema` equal to `kit.whole-part.v1`, the full `revision`, a named `reviewer`, an `options` object, measured booleans `vendor_loadable` and `application_usable`, references `original`, `output` and `native`, and an `audits` object.
Each reference has a relative `path` and lowercase `sha256`. Keep everything under the manifest directory.
Native report references resolve from that report's directory. Other references resolve from the manifest directory.

Supply a SOLIDWORKS schema 2 `NativeAcceptance/VerifyBatch.py` report with exactly the original then the generated file.
Retain its complete evidence directory, including both healthy controls, case details, semantic comparisons, every driving edit, restoration and fresh reopen.
The gate compares native models and edits using the existing measurement tolerances and requires distinct process and session identities.
The comparison requires at least one supported solid body, a sketch, driving parameters and matching native inventories. Legitimate renamed or reordered representations may remain blocked.

Each audit reference below identifies a JSON receipt. Its `scope` contains `revision`, `source_sha256` and `output_sha256`.
Include `owner`, `audit`, `status` equal to `passed`, empty `failures` and a nonempty `evidence` list of pinned supporting files.

| Key | Audit | Additional receipt fields |
| --- | --- | --- |
| C1 | donor_free | Retain the donor review in evidence |
| C2 | clean_runtime | `clean_output_sha256` matching the generated part |
| C3 | lossless_transfer | Empty `dropped`, `missing`, `unresolved`. Map every required capability to `passed` in `capabilities`, including features, sketches, parameters, constraints, planes, origin, bodies and geometry |
| C9 | complete_implementation | Retain the implementation review in evidence |
| C10 | blind_generalization | Nonempty disjoint lists of `training` and `blind` hashes and empty `unvalidated_rules`. Blind hashes must be unique and exclude the original, output and control |
| C11 | field_provenance | Empty `unmapped_fields` and nonempty `findings` paths under `re/`. Each finding must have a matching file reference in the receipt's `evidence` list |
| regression | original_replay_and_regression | Pinned `before` and `after` ranking references and empty `regressions` |

The gate recomputes original closure with `GapRanking.Compare`. A changed grouping rule, a lost feature, reduced coverage, reserved input, unresolved gap or regression blocks completion.
The report retains the audit records, file hashes, sessions, measurements, edits, comparison and reasons for refusal.

## Native comparison coverage

Keep the comparisons produced by the native batch for each baseline and every edit.
The gate checks semantic rows, sketch identities, active configuration, parameter values, topology and boundary geometry against the recorded measurements.
Missing or duplicate comparisons block completion. A changed body name alone cannot establish geometry change.
The independent reviewer remains responsible for confirming that the records came from the declared software and that findings explain every field.

## Process evidence

`python -B CheckWholePartEvidence.py` passed on Windows with a temporary controller ledger and simulated receipts.
The check exercises the command through subprocesses, including a drained intake, additional input, missing audits, changed revisions, duplicate sessions, failed controls, incomplete cases, exposed holdouts, lost content, regressions and a changed reopen file.
The expanded checks also reject a renamed body without a shape change, unrelated semantic rows, duplicate comparisons, substituted measurements, an original reused as blind evidence and missing finding files.
These are simulated process results. No native part has earned acceptance from this exercise.

See [queue drain assessment](QueueDrainAssessment.md) for automatic execution.
