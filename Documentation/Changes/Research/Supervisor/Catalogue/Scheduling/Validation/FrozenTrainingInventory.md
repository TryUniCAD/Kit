# Check training exposure before independent verification

The rule freeze now combines newly inventoried training identities with
the training identities already retained for each active worker. Each
worker pin covers the count and SHA-256 of that sorted set. The persistent
exposure database keeps its existing schema.

Use the [independent gate](../DisjointRuleValidation.md) with a fresh freeze
from a complete, trusted store. Refill checks the pins in its selection
transaction. Verification checks them before loading validation cases
and again after comparison. A new training identity makes an earlier
baseline stale. Ordinary validation reservations do not change the
training inventory. Existing worker holds remain in force.

A mismatch stops the command. Recover the full store and check its
provenance before freezing again. Never create a fresh baseline from an
incomplete restore to silence the check. This comparison cannot detect
rollback of an entire database and its matching baseline, recover lost
reservations or prove the original exposure survey was complete. It does
not lock external evidence for the duration of a comparison.

Six isolated Python processes exercised SQLite and the verification loop
with synthetic projections, cases and frozen input checks. A valid union
of overlapping training sets reached the synthetic comparison. Removing,
substituting or reassigning a training token and adding later training
blocked comparison. Deletion during projection blocked the final result.
No native application, original part or unseen validation case was used.

Before a new freeze, [check declared training locations](TrainingScopePrecheck.md) against the owner inventory.
To check the overlap with a separately published scalar ledger, use the
[offline aggregate comparison](CompareScalarTraining.md) and review
[how later training affects counts](../../../../../../Gotchas/Research/Automation/ScalarOverlapAfterFreeze.md).
For prior scalar exposure, [bind the scalar snapshot at freeze and verification](ExcludeScalarSaves.md).
