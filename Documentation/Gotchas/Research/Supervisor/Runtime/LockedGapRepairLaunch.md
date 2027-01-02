# Locked ledger during repair launch

An idle probe should notice reader results published while a repair pass ran.
If the pre-launch ledger read failed and the first successful idle read became
the baseline, it silently consumed those results. A Windows process replay
with an exclusive SQLite lock stayed idle at the 30-second probe.

Keep the last successful pre-launch result set. If none exists, compare
against an empty set until a launch can record its own snapshot. This may
repeat one idle pass for old results. The dispatcher still checks eligibility
and budget before any model call.
