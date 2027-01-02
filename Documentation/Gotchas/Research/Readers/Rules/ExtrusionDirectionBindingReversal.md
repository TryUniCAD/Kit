# Reversal in extrusion direction bindings

## Expectation

A read rule's direction vector can appear ready to store in the neutral extrusion's `direction` field.

## Actual behavior

[PrincipalBossDirection](../../../../../re/automation/InferenceGrid/Authoring/Independent/PrincipalBossDirection.py) returns an effective vector that already includes the source reversal.
[SolidWorksProjection](../../../../../re/automation/NativeAcceptance/SolidWorksProjection.py) applies the neutral `reversed` flag to the stored vector when it computes the effective direction.
A reversed source can therefore be flipped twice if replay stores the effective vector and the neutral flag also records reversal.
Source inspection confirmed the two sign operations. A synthetic process smoke check verified the refusal.

## Workaround

[Shared read rule application](../../../../Changes/Research/Working/Rules/SharedReadRuleApplication.md) requires the source proof to report `reversed: false` for an extrusion direction binding.
It also requires the neutral reversal flag to be false, its default when omitted.
A true, unknown, or invalid reversal at either boundary prevents application.
