# Reviewed gap workers

Set `intake.reader.reviewed_rules` to an absolute knowledge store directory
in the gap controller configuration. Leave it out to keep legacy intake.
The supervisor checks for a [changed roster](ReviewedRuleIntakeWake.md)
even when the source files stay the same. The digest includes the verified
gate history and dependencies of each admitted rule.

[Rankings and selections](ReviewedRosterRanking.md) carry the same digest.
The controller includes it in job identity and sends the store path to its
worker through `GAP_REVIEWED_RULES`. Reader investigations, retained
comparisons and rule workers check the roster on original part reads.
Bare SDK probes can describe the baseline only. They cannot establish
a repair cause for a reviewed read.

The controller freezes the reviewed roster again when settling a worker
result. It holds the knowledge and gate history read locks through the ledger
writes for both normal and interrupted attempts. If the roster has already
changed, the result is held as `waiting_evidence` without completed credit.
Model dispatch checks the store during custody checks. This adds work
per check for opted-in stores. It does not grant model or capture permission.

## Evidence

A Windows controller process at e976203ca5 ranked the P03 baseline with an
empty store. Adding only an invalid candidate to the private store made
the old inputs unavailable and the next wake published a different roster
digest. Repeated wakes on either unchanged store retained the same pins.
No workers were configured. A separate synthetic direction rule passed
the real gate and filled a missing field. Suspension blocked publication
with the prior roster. These checks do not prove blind CAD accuracy,
live model behavior or native acceptance.

See [original part replay](ReviewedOriginalReplay.md) for before and after reports.

`CheckGapIntake.py` includes a process case that changes the roster after
the final input check and checks that the controller ledger holds the stale
result. Execution of that added case is pending.
