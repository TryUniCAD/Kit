# Invalid retained controls can stop unrelated gap selection

A damaged retained-control receipt is expected to hold its recipe for evidence
repair. Previously, a preflight exception escaped the selector and prevented
independent gap decisions from being produced. The selector now returns
`retained_held` for that recipe and retains the original error in its reason.
Repair or replace the invalid evidence under the existing provenance process;
the hold does not authorize a new capture. Global exposure holds still apply.

The synthetic offline process smoke is described in
[retained control preflight holds](../../../Changes/Research/Working/Rules/RetainedControlPreflightHolds.md).
