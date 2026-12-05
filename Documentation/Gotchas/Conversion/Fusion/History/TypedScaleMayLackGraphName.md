# A typed Fusion scale can lack a qualified graph name

## Expectation

An unknown class error from `BuildGraph` means the low-level record still contains opaque bytes.

## Actual behavior

The existing native catalog already decoded all nine version-3 scale fields.
The named graph vocabulary lacked the class declaration and rejected GUID `D45FD6C4-161B-4240-BFAC-83A7C2C97A0C`.
The eight preserved scale records had no opaque scale or inherited group before the repair.
Adding a name therefore did not decode new bytes or qualify complete feature semantics.

## Workaround

Inspect the existing typed groups before reporting a grammar gap.
Bind the named declaration to the exact catalog schema.
Verify complete payload consumption, independent native values and exact record reconstruction.
Require the saved version, base, class space and typed groups before naming the scale.
Preserve unknown-version records as partial evidence and refuse qualified graph admission.

The [saved-scale change](../../../../Changes/Fusion/History/SavedScaleNamedSchema.md) records the actual observations and next strict refusal.
The [candidate proof](../../../../../re/CadCampaign20261204/FusionScaleSemantics/Evidence/SchemaCandidateProof.json) preserves both the original typed state and exact candidate reconstruction.
