# Field-offset searches need object and leaf proof

## Expectation

A matching displacement identifies a stored object field, and unwind ranges enumerate its accessor functions.

## Actual behavior

A stack-local string uses the same displacement as the candidate segment field.
An unrelated metadata expression also forms a 32-bit value with that displacement.
Neither establishes the segment field producer.
The actual setter is a leaf function absent from the unwind table.
The stream size call also uses a virtual-base adjustor thunk instead of the exported implementation address.

## Workaround

Prove the object receiver and access width before assigning a field meaning.
Include bounded leaf accessors and verify real call instruction boundaries.
Resolve interface slots through the exact-build type hierarchy and thunk targets.
Keep unresolved producer and finalization stages explicit.
[The exact-build facts](../../../../../../re/CadCampaign20261205/ActStorage/LoaderFacts.json) retain the addresses, module hashes and excluded assumptions.
