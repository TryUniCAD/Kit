# Retained mirror end-state attributes need separate ownership checks

## Expectation

Checking the current mirror bodies and their attributes also checks the feature's retained end state.

## Actual behavior

The exposed baseline retains a time attribute in state 13 that state 14 replaces.
A framed mutation changed only that historical attribute's owner to the reflected body.
Current-state geometry and ownership remained valid.
The earlier reader accepted the archive because state 13 received geometry checks without complete attribute closure.

## Workaround

Check disjoint body reference closure and reciprocal attribute chains in each retained result state.
Check the mirror end state even when its geometry matches the current state.
Do not infer historical attribute ownership from current-state geometry.

## Evidence

The [repair entry](../../../../Changes/Fusion/Readers/FusionMirrorOwnershipClosure.md) describes the reader and neutral-validation fixes.
The [repair report](../../../../../re/CadMirrorStrict20261205/Evidence/OwnershipRepair/Report.json) records the source revision and framed regression results.
