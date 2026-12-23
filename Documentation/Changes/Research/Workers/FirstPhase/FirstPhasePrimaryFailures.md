# Preserve first-phase primary failures

A failed first-phase measurement or save can also fail during document cleanup.
`ProgramFirst` now preserves the original exception when both operations fail.
It calls the existing cleanup helper from PR489 and rethrows the original exception.
Successful work still uses ordinary cleanup and retains the document-count guard.
A cleanup failure after successful work still fails the phase.

This applies to the internal catalogue authoring pipeline.
It adds no command or configuration option.
The helper records secondary cleanup details in `Exception.Data` and standard error.
This public branch does not serialize those details into its older timing receipt.
Other phase cleanup sites remain unchanged.

## Evidence and limits

The original composed mirror pilot reported only an unsaved-document cleanup error.
A subsequent diagnostic composition retained the actual `IMassProperty2.set_SelectedItems` exception, HRESULT `0x80010105`.
It recorded the cleanup error separately in all three retained attempts.
The command still failed, and every owned native process exit was observed.
This diagnostic repair does not fix that API fault or establish native output acceptance.

The native evidence belongs to composition `6afe4b3a2eb8e57e4dd6a139bae857b14f544b9f`.
Its first-phase body matches this change before the final document-count guard.
Its cleanup helper is byte-identical to PR489 at `f43f11ee1ddd4867e04b01082e27226b92e1f832`.
That composition also contains separate timing diagnostics absent from this public delivery.
Two installed-interop compiler checks passed there without starting CAD.
The standalone public delivery also passed an installed-interop compiler-only process in 2.9730087 seconds.
It checked the P03 block configuration without starting CAD.
Every compiled source file and the external interop assembly were hashed.

See the [source-bound evidence](../../../../../re/automation/Acceptance/CatalogueFirstFailure/Evidence.json) and [owning task](../../../../../re/automation/Acceptance/CatalogueFirstFailure/Task.json).
The [cleanup gotcha](../../../../Gotchas/Research/Authoring/FirstPhaseCleanupMasksFailures.md) records the failure mechanism.

## Accepted CI rollout

The older stacked base lacks the workflow required by the current trusted CI aggregator.
This delivery adopts the exact accepted PR467 workflow from main `32d8c3821b75b0e9fafede72fca0f4ab6b4b735e`.
The workflow blob is `b93a1bb8f213cb967b52ce32153b53d3971c82e5`.
Only its canonical job-registration block is added to the existing CI allowlist.
All previous jobs and trusted security gates remain required.
Workflow validation runs remotely.
