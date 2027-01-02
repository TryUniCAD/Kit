# Retire interrupted independent projections

Run the [independent rule gate](../DisjointRuleValidation.md) with a fresh
freeze and retain the exposure database between invocations. The verifier
commits a pending marker with the initial reservation before reading case
evidence. Only a compared case with successful final input and ownership
checks receives a completion marker. The database uses the reserved
`@projection/` slot prefix in the refusal table. It retains the existing
three-table schema.

A retry skips pending cases, concurrent claims and prior reservations
without completion evidence. Supply fresh disjoint cases to reach the
required count. A successful comparison can be replayed by the same
owner. A caught comparison failure still refuses the rule. Never clear
reservations or pending markers to retry an interrupted case.

Completion covers the comparison. A later report write can still fail.
These markers do not authenticate historical reports or grant permission
to capture new data. No owner configuration changed.

Eleven synthetic subprocess invocations exercised the verifier loop and
SQLite. A forced exit during projection left a retry held. Adding a fresh
case allowed two other cases to qualify. Successful replay, caught failure,
failed final checks and missing legacy markers behaved as expected.
Six training inventory scenarios also passed. The fixture substituted
synthetic projections, cases and external pin checks. It did not run CAD
or validate unseen parts.
