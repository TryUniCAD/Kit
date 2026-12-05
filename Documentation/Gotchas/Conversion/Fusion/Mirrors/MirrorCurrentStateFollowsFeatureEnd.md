# Mirror current history can follow the feature end

## Expectation

The mirror's `endModelHS` equals the current journal state.

## Actual behavior

The exposed baseline's mirror ends at state 13, while the journal's current state is 14.
Both states retain the same two cuboids, handles, and face names.
State 14 changes the original body's attribute-chain revision.
Using only the feature's end state loses the current saved attribute relationships.

## Workaround

Validate the feature's predecessor and end states separately from the current journal state.
Check complete current body ownership, attribute-chain reciprocals, geometry, and names.
Keep the empty predecessor and all retained history states in the source census.
Do not require every modifying feature to end at the current journal state.

## Evidence

The [mirror replay report](../../../../../re/CadMirrorStrict20261205/Evidence/Report.json) records the exact input and retained states.
The [change entry](../../../../Changes/Fusion/Readers/FusionBodyMirrorProjection.md) describes the checked reader boundary.
