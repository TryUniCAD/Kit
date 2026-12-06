# Reader and writer failure correction

Failed `EncoderRoundTrip.Command` reader and writer runs can dispatch approved codec corrections automatically.
Use `--codec-repair-plan PATH`, or install the plan at `~/.kit/desktop/ReaderWriterRepair.json`.
The catalogue repair profile remains separate.

The plan contains `schema: 1`, the approved Git `base`, and one or two `repairs` entries.
Each entry contains absolute `request` and `store` paths, `request_sha256`, `job`, `receipt`, and a pinned qualification `image`.
The request uses the existing `CodecPatch` contract: tracked format evidence, approved modules, and independent held-out measurements.
Authorize each `reader` or `writer` contract once.

After a failed or incomplete result, the dispatcher retains that diagnostic and generates the approved correction.
The existing promotion path validates the inference receipt, checks donor replay patterns, and evaluates independent cases without CAD.
The failed result supplies diagnostic context only. It cannot replace independent format evidence or qualification expectations.

Results live in `OUTPUT/CodecCorrection/Result.json` beside the generated patches and pinned request copies.
A blocked correction keeps its reason. Successful offline qualification records `awaiting_native_acceptance`.
The original failed batch remains failed. The dispatcher does not apply its patch or claim native acceptance.
Native application measurement and ordinary PR review remain required before deployment.

For saved results, run `python re/automation/EncoderRoundTrip/CodecCorrection.py --result RESULT --plan PLAN --output OUTPUT`.
Use output outside the checkout. Retained correction directories cannot be overwritten.

## Verification

Source inspection confirms dispatch from both ordinary round trips and desktop batches.
No model requests, CAD runs, offline qualification, or production acceptance were executed during implementation.
Process regression coverage exercises the saved-result command and rejects unapproved source revisions before model execution.
The repository formatter excludes the research tree by configuration.
