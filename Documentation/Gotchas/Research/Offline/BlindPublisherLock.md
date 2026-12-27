# A submitter can exit before the verdict publisher

A parent-held SQLite reservation ends when the submitter exits. A child
that is still applying the verdict can then race an independent replay.
Direct chain invocation also skips parent-only checks.

Keep the [reservation in the committing process](../../../Changes/Research/Working/Rules/BlindVerdictReservation.md).
A process smoke killed the submitter and observed a busy exposure writer
until the chain released its reservation.
