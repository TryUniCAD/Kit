# Replay the sealed SOLIDWORKS P04 cut readback

## Scope

The [paired preflight](../../../../../re/automation/PairedEvidenceManifest.py) accepts the original SOLIDWORKS P04 readback for eleven cut variants.
It calls the [final body verifier](../../../../../re/automation/P04FinalBodyEvidence.py) offline.
The verifier compares SOLIDWORKS measurements before and after rebuild with the historical Fusion observations.
The Fusion observation for baseline B preceded the repeat export.
The other ten came from reopens in the same process.

## Supply the evidence

1. Use a clean, complete checkout with the original capture and collector commits.
2. Keep the operator's `receipt.json`, `plan.json` and `measurements.json` together outside the checkout.
3. Include a separate Fusion P04 record even when you supply the SOLIDWORKS readback.
4. Follow the [version 1 manifest procedure](../PairedEvidenceManifest.md#solidworks-p04-replay) to seal and run the request.

The [historical cut body evidence](../../Readers/Comparison/HistoricalCutBodyEvidence.md) records the private receipt, measurements and normalized report digests for [collector `face264e`](https://github.com/TryUniCAD/Kit/blob/face264e8957c0e090d0f8f640079b5bdf511af9/re/automation/PairedCaptures/SolidWorksAuthoring/P04Readback.cs).
Use the receipt digest for `input_sha256` and the normalized comparison digest for `report_sha256` only for that run.
The public [SOLIDWORKS capture receipt](../../../../../re/automation/PairedCaptures/P04/solidworks-c1986308375a/receipt.json) and [Fusion capture receipt](../../../../../re/automation/PairedCaptures/P04/fusion-9cf53a55ea8b/receipt.json) identify the original archives.
Neither capture receipt replaces the private readback receipt.

## Checks and limits

Both `capture_revision` and `target_revision` must preserve the paired specification and both P04 capture directories from `89c25945f5833ad9c3a1c6c683df510b5702dd54`.
The preflight checks each of the 22 archive digests against the corresponding variant in the reproduced report at each distinct revision.
It rejects changed inputs and duplicate JSON keys in the private records.

An accepted replay records `verified_same_format_observations` for SOLIDWORKS only.
The separate Fusion record retains its own status.
Exit `1` means the preflight refused the request.
Check the original files and independent digests before retrying.
Exit `2` means readiness remains blocked, with zero qualified pairs.
The [A02d parent](../../../../Reference/Research/AutomationSteps.md) still requires independent admission and frozen-rule evaluation.
This replay establishes no editable conversion or native acceptance.

## A02d-PairedCutAdmission

On 2026-12-28 jdharcourt took the offline preflight on `feat/paired-evidence-admission-20261228-d8feb8` for B02.
OpenAI runs T3 Code Codex /root 01a2bdc9-7829-7ff2-82bb-496b76b4475d (gpt-6.3-astra high).
This child reserves no CAD session. Its delivery requires process checks for missing custody, legacy handoff, invalid pins and report substitution.
Positive replay needs the original operator's sealed inputs. Joint admission, frozen rules and semantic qualification stay open.
Project synchronization requires project access.

## Verification

At `d8feb8edf3b923258895c010bc3280dd974adf25`, Git showed no changes to the specification or either P04 capture directory since `89c25945`.
The verifier and its dependencies imported under Python 3.14.
The original private readback was unavailable for this check.
The historical measurements do not establish a successful replay through this preflight.

At `4ace13ff688750e6d1043a3b2f04e6fb1470de09`, all 38 manifest cases passed on [candidate `782fc54651`](https://github.com/TryUniCAD/Kit/actions/runs/52360068556), including eight P04 cases.
The [assembly replay gate](../../Readers/Assembly/PinnedAssemblyReplay.md) tracks a separate Windows timeout on later candidates.

On 2026-12-30 the [paired source replay](PairedSourceReplay.md) verified the original-order controller run at `9fc3c9a238` against both P04 archive sets.
Its private receipt, source and normalized report have different digests from the earlier `face264e` run.
