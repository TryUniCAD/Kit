# Keep both decision pins for handoff verification

## Expected behavior

An owner handoff with sequence evidence verifies each step from the retained zero-observation decision.

## Earlier behavior

The offline handoff draft rechecked the final observations and required a nonempty predecessor field.
The predecessor could refer to a missing decision or a different observation history.

## Procedure

Retain the first and final decision digests independently.
Pass both digests and every intermediate decision to the handoff.
The [history verifier](../../../Changes/Research/Writers/OwnerMeasurement/WriterDecisionHistoryVerification.md) checks each supplied file against its successor.
