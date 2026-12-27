# Qualify a measured SOLIDWORKS part writer case

The [offline dispatch journal](../../../Changes/Research/Writers/OwnerMeasurement/WriterDispatchJournal.md) records each callback before execution and retains accepted evidence after return. Preserve the completion digest and both decision endpoint hashes separately for [offline replay](../../../Changes/Research/Writers/OwnerMeasurement/VerifyWriterDispatchJournal.md). An unmatched start requires investigation before another attempt.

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

## Prepare observation phase inputs offline

Run [the phase preparation tool](../../../../re/tooling/sw2026/PrepareWriterPhaseInputs.py)
in a trusted Windows checkout with the SDK dependencies.
Keep the owner bundle and the original expectations file in separate locations.
Use the request SHA-256 printed by the preparation adapter and the independently supplied SHA-256 of the expectations file.
Both control files must be present at their pinned Windows locators.
Supply the SOLIDWORKS executable and its independently recorded SHA-256.
Choose a fresh output directory with an existing parent outside the bundle and source tree.

```powershell
python -B re/tooling/sw2026/PrepareWriterPhaseInputs.py `
  --bundle OwnerBundle --request-sha256 $RequestSha256 `
  --expectations Expectations.json --expectations-sha256 $ExpectationsSha256 `
  --executable $SolidWorksExecutable --executable-sha256 $SolidWorksSha256 `
  --output PhaseInputs
```

The tool checks the bundle and regenerates the candidate in memory from the pinned neutral input.
It checks the control file digests separately and converts the expected edit from millimetres to metres.
It publishes `PhaseInputs.json` and four pinned request files in one operation.
An invalid pin, missing input, occupied encoded locator or existing output prevents publication.

The request files match the [observer](../../../../re/tooling/sw2026/ObserveEncoderRoundTrip.py)
`phase` input contract.
They refer to the current Windows paths, so keep the inputs at those paths.
Only `CandidateGenerated.json` requests an edit.
`CandidateReopen` needs the later native save and a verified derivative digest.
Use the linked [observer scope note](../../../Gotchas/Research/Writers/ObserverPhaseInputScope.md)
when deciding which native procedure can use these inputs.

The connector performs no native operations.
The custody record, regenerated candidate and pinned controls are evidence of offline preparation.
Native write verification remains pending until separate observation and comparison establish the required results.

When the observer runs its own `author` or `measure` workers, each phase also publishes
`Custody.json` before its result is admitted. It records the parent-observed worker PID,
UTC launch and exit observation times, exit status, timeout flag, and SHA-256 digests of
the request, record, and worker log. The record digest is null if no record was produced.
The worker PID is separate from the SOLIDWORKS identity in `Record.json`. An empty worker
log is valid. Direct `phase` invocations do not create this parent custody file.

The owner comparison requires these four files beside each observation, including
the optional final control. It verifies the recorded hashes, exact request, exit,
and worker and native process chronology, then retains custody pins for review.
See [worker custody verification](../../../Changes/Research/Writers/OwnerMeasurement/WriterWorkerCustodyVerification.md).
The pins do not authenticate the observer or grant native acceptance.

## Prepare a fresh candidate reopen offline

Use the phase preparation directory and its separately retained `PhaseInputs.json` SHA-256.
Supply the four raw JSON records from the observer's `phase` command.
Use the SHA-256 values independently recorded for those outputs.
Keep `Edited.SLDPRT` beside the `CandidateGenerated` observation JSON.
Choose a fresh output directory with an existing parent outside the phase inputs, owner bundle and source tree.

```powershell
python -B re/tooling/sw2026/PrepareWriterReopenInput.py `
  --phase-inputs PhaseInputs --phase-inputs-sha256 $PhaseInputsSha256 `
  --control-before Before/Record.json $BeforeSha256 `
  --edit-control EditControl/Record.json $EditControlSha256 `
  --candidate-generated Candidate/Record.json $CandidateSha256 `
  --control-after After/Record.json $AfterSha256 `
  --output ReopenInput
```

[The handoff command](../../../../re/tooling/sw2026/PrepareWriterReopenInput.py) checks the phase requests against custody.
Each observation must match its phase and source digest, and report a normal exit for a distinct owned SOLIDWORKS process.
The command checks the edited depth and the derivative digest from the candidate's save record.
It publishes `CandidateReopen.json`, with no edit, and `ReopenInput.json`, which pins the evidence and request.
The record stays at `awaiting_fresh_reopen` with write verification pending.
If evidence is missing or inconsistent, the command reports a hold and publishes neither file.

This command launches no phase.
The owner still needs a fresh process for the reopen and independent measurement comparisons for native acceptance.

## Compare the five owner observations offline

Use the [owner handoff command](../../../../re/tooling/sw2026/PrepareWriterOwnerHandoff.py) after the owner has recorded the fresh reopen.
Keep the phase inputs, owner bundle, source files, and observations at the recorded Windows paths.
Use the retained `ReopenInput.json` digest and the independently recorded digest of the fresh reopen record.
Supply the original expectations file and its independent digest. Choose a fresh output directory with an existing parent.

```powershell
python -B re/tooling/sw2026/PrepareWriterOwnerHandoff.py `
  --reopen-input ReopenInput --reopen-input-sha256 $ReopenInputSha256 `
  --candidate-reopen Reopened/Record.json $ReopenedSha256 `
  --expectations Expectations.json --expectations-sha256 $ExpectationsSha256 `
  --output OwnerHandoff
```

The comparison uses the pinned neutral line loop and independent depth and control expectations.
It covers a forward blind boss with the original round-trip observer's default feature names and density contract.
It checks five distinct owned process lifetimes, the saved derivative, and agreement across the controls and candidate states.
If evidence fails these checks, the command reports a hold and publishes no directory.

`OwnerHandoff.json` records the pins and comparison counts with write verification pending.
Check `control_after_reopen` to see whether the trailing control followed the reopen.
The ordinary four-phase preparation collects ControlAfter before issuing the
reopen request. To check a fresh control after that reopen, supply
[`--final-control RECORD SHA256`](../../../Changes/Research/Writers/OwnerMeasurement/WriterFinalControl.md).
The resulting handoff retains the original control too.
The [round-trip packer input note](../../../Gotchas/Research/Writers/RoundTripPackerRequiresMeasureRun.md) describes the separate packaging requirements.

## Verify two independent rebuilds offline

After the six-observation handoff, run the [rebuild verifier](../../../../re/tooling/sw2026/VerifyWriterRebuilds.py)
in the trusted Windows checkout. Keep the owner bundle, phase inputs, independent
expectations and all observation and worker custody files at their recorded paths.
Supply the independently retained SHA-256 of `OwnerHandoff.json` and a fresh output
directory with an existing parent outside those inputs and the source tree.

```powershell
python -B re/tooling/sw2026/VerifyWriterRebuilds.py `
  --handoff OwnerHandoff/OwnerHandoff.json --handoff-sha256 $HandoffSha256 `
  --output RebuildEvidence
```

The verifier requires the final control after the reopen. It rechecks the phase
requests, observation and worker custody pins and regenerates the candidate in two
fresh Python processes under the existing generation guard. Each build must match
the measured candidate and preparation manifest byte for byte, including its
neutral digest, exact native locator and epoch. The output retains both build
directories and `RebuildEvidence.json`; a mismatch publishes no output directory.
This verifies one packing prerequisite only. It creates no measurement receipt and
leaves native write verification pending.

## Select the next owner observation

Use the [offline phase selector](../../../Changes/Research/Writers/OwnerMeasurement/WriterObservationSequence.md)
to check the complete recorded history before preparing another observation.
After the fresh reopen, supply a separate final control. The owner retains
all launch decisions and must check for omitted or interrupted work.

## Normalize owner evidence for packing

Task `A12-OwnerPackingEvidence` is owned by Codex on
`codex/offline-measurement-connector`, depending on PRs #867, #869 and #872.
Its scoped exit is a verified offline transformation with explicit packing holds;
native receipt and conversion acceptance remain open. Project item mapping was
not established for this task.

Run `PrepareWriterPackingEvidence.py` with the independently retained paths and
SHA-256 pins of `OwnerHandoff.json` and `RebuildEvidence.json`, and a fresh output
directory outside the inputs and source tree. Use `--handoff`, `--handoff-sha256`,
`--rebuild`, `--rebuild-sha256`, and `--output` respectively.

The [offline exercise](../../../Changes/Research/Writers/OwnerMeasurement/WriterPackingEvidence.md#synthetic-process-exercise)
checks the handoff using synthetic worker records. Use `phase_order` for chronology.
The intermediate control precedes the fresh reopen. A separate final control
follows it. The report retains the original observer role for each phase.

The command replays the six-phase owner comparison, repeats both isolated guarded
rebuilds, and compares the retained rebuild files with the repeated output. It
publishes normalized phase states, observation and worker custody pins, numeric
checks, and the derivative pin only after those checks pass. The result remains
`packing_held`: the legacy packer requires its own five-phase observer result and
custody layout. This intermediate is not a measurement receipt, and it does not
replace or bypass the packer's checks. Native write verification stays pending.

## Preflight retained packing evidence

Run `CheckWriterAttestationPrerequisites.py` on Windows with `--packing` and
the independently retained `--packing-sha256`. Supply the independently
retained `--sequence-root-sha256` and `--sequence-sha256` with each
`--sequence-predecessor` in chronological order for complete decision replay.
Keep the original pinned paths available.

The command rechecks the owner comparison, retained build files and custody
read-only. Its standard output reports verified offline checks and outstanding
prerequisites. A completed diagnostic stays pending. See the
[attestation preflight](../../../Changes/Research/Writers/OwnerMeasurement/WriterAttestationPreflight.md)
for the command and exit codes.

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
