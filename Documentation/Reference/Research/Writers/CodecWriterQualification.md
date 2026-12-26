# Qualify a measured SOLIDWORKS part writer case

Use this procedure for a public `.sldprt` writer contract in research codec promotion.
Run the measured cases in a POSIX environment. The qualification container already provides this environment.

1. Select at least two independent samples. Record a feature history value and a driving parameter value for each sample.
2. Select the output filename. Keep the exact neutral document name and the `.SLDPRT` extension used for measurement.
3. Use `C:\KitSdkCandidates\` followed by that exact filename as the encoded native locator.
4. Prepare each generated archive for its locator and creation epoch. Use [the preparation tool](../../../../re/tooling/sw2026/PreparePlainPartEvidence.py).
5. Measure each archive separately under the [CAD success criteria](../../Operations/CadSuccessCriteria.md).
6. Store each CLI measurement envelope as a tracked JSON file under `re/`, `examples/`, or `tests/`.
7. Record the sample hash, the semantic expectations, and the `native_measurement` fields for each contract case.

The measurement envelope has a `written_at` creation epoch and a `receipt` object.
Use the passing receipt for the exact archive generated in step 4.

| Field under `native_measurement` | Value |
| --- | --- |
| `file` | Repository-relative path to the measurement envelope |
| `sha256` | SHA-256 digest of the complete envelope file |
| `output_basename` | Exact destination filename used for the measurement |
| `native_locator` | Exact encoded locator under `C:\KitSdkCandidates\` |
| `archive_sha256` | Digest of the measured archive in the envelope's `receipt.builds` list |

Each case must select a distinct archive digest. Cases can reference the same envelope when the receipt covers several archives.
Qualification reads the committed envelope and mounts a verified copy read-only. Regression replay verifies and stages the checkout copy.
Both paths pass the envelope to `kit convert --native-measurement` and check the result against the selected archive digest and length.
Qualification then uses the pinned reference decoder to check feature history and driving parameters.
Regression replay applies the contract's same semantic checks through the checkout decoder.

## Prepare an owner measurement request offline

Use the [measurement preparation adapter](../../../../re/tooling/sw2026/PrepareWriterMeasurementRequest.py)
for an authored neutral SOLIDWORKS part in the bounded Front-plane line-loop blind boss family.
Use a trusted checkout and the SDK dependencies.
Supply the exact absolute Windows part locator, the Unix creation epoch in seconds, and a fresh output directory.
Keep the output directory outside `src/` and create its parent before running the command.

Supply a separate expectations JSON file from the owner.

| Field | Value |
| --- | --- |
| `control` | Original control with its absolute Windows `native_locator` and lowercase `sha256` |
| `edited_control` | Independently authored edited control with the same fields |
| `initial_depth_mm` | Expected original blind depth in millimetres |
| `edit` | Object with `dimension` set to `depth` and `value_mm` set to the expected absolute edited depth |

Use distinct part locators for the candidate and the two controls.
The adapter checks the depth against the neutral model and verifies that the edit changes the driving dimension.
The owner supplies the control pins. The adapter does not open either control.

```sh
python re/tooling/sw2026/PrepareWriterMeasurementRequest.py \
  --neutral Neutral.json --expectations Expectations.json \
  --native-locator 'C:\KitSdkCandidates\Example.SLDPRT' \
  --written-at 1767225600 --output OwnerBundle
```

Give the owner the complete output directory. It contains the candidate, `Candidate.json`, the original inputs, and `MeasurementRequest.json`.
The request records the candidate and input byte counts and SHA-256 digests.
The owner verifies these digests and the control pins before running separate native measurements.
The request remains at `awaiting_native_measurement` until the owner runs the native procedure and records independent evidence.
If preparation fails, correct the inputs and use a fresh destination.

## Assemble a request offline

Use the opt-in builder to prepare a public `.sldprt` request for `codec-patch`.
Commit the case files, measurement envelopes, and research note before you run the builder.
The checkout can be sparse if its local Git object database contains these files.

Create an input JSON object with the following fields.

| Field | Value |
| --- | --- |
| `name` | Patch name with 4 to 19 ASCII letters and an initial capital |
| `base` | Full commit ID at the research checkout's HEAD |
| `scope` | Scope of the independently recorded finding |
| `reference` | Repository-relative path to the format rule's research Markdown under `re/` |
| `rule` | Independently documented format rule, up to 3,200 characters after trimming |
| `modules` | One to twelve distinct Python paths under `src/convert/adapters/` or `src/convert/Formats/` |
| `discovery_sha256` | Nonempty list of discovery sample SHA-256 digests |
| `cases` | Two to sixteen independently supplied qualification cases |

Supply `file`, `expect`, and `native_measurement` for each case.
Use repository-relative paths for both files.
For `expect`, supply the independently recorded scalar values keyed by their document pointers.
Include a feature history pointer and a parameter pointer in each case.
At least one shared pointer must have distinct values between cases.
For `native_measurement`, supply the table fields above except for `sha256`.
Select the exact archive digest, filename, and locator from the retained measurement evidence.

From the research checkout, run the builder with your input path and a new output path.

```sh
python re/automation/BuildWriterRequest.py --inputs WriterInputs.json --output WriterRequest.json
```

Use `--root` to select a different local research checkout.
The builder hashes committed sample and envelope bytes, checks the selected build row, and validates the contract.
It prints the base commit and the SHA-256 digest of the new request.
If validation fails, correct the supplied inputs or restore the pinned Git objects before retrying.
An existing destination prevents publication.

The request carries the supplied expectations and references to existing measurements.
Preparation checks input consistency only. Qualification still requires independent evidence, a settled inference receipt, and execution through `codec-patch`.
The builder leaves job submission and qualification to the operator.

## Qualify and replay a supplied candidate

Pass the assembled request to `codec-patch` with the completed inference job
and receipt, an explicit replacement JSON file, and a locally installed
qualification image ID.

```sh
python re/automation/CodecPatch.py --request WriterRequest.json \
  --store Store --job "$JOB" --receipt "$RECEIPT_SHA256" \
  --candidate Candidate.json --image "$IMAGE_ID" \
  --replay-writer-contract --output Writer.patch
```

Run this command from the trusted research checkout at the request's base.
Replace `$IMAGE_ID` with the full `sha256:` image ID. The candidate JSON maps
each approved module path to its complete replacement source.
Replay mode requires that file and accepts only measured public SOLIDWORKS part
contracts. It uses the existing receipt and discovery checks.

The command observes the base and candidate against the pinned cases. It then
reads the generated contract from the Git index and replays its cases through the
same restricted container and pinned reference decoder. A failed qualification,
failed replay, unavailable image, or existing destination prevents publication.
The JSON result binds the patch to its base and receipt and reports the replay
case count, image ID, and SHA-256 digests of the request, candidate and staged
contract. The command produces a patch for review without applying it.

## Replay a contract

Run `python re/automation/CodecPromotion/CheckContract.py CONTRACT.json` from a
prepared, trusted POSIX checkout to run its regression checks. This entry point
executes the checkout codec on the host. For a supplied candidate, use the
sandboxed replay command above.
See [the checkout execution gotcha](../../../Gotchas/Research/Encoder/WriterContractReplayRunsCheckoutCode.md).
On POSIX, the public CLI writes to a temporary host path and encodes the measured locator from its exact basename.
See [the destination gotcha](../../../Gotchas/Research/Encoder/MeasuredWriterQualificationLocator.md) for platform behavior.

The `research_candidate` stage and other format contracts keep their existing case fields.
See [measured part publication](../../../Changes/Solidworks/Construction/SolidworksMeasuredPartPublication.md) for the public writer's scope and receipt requirements.
