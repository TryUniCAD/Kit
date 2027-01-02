# Wake gap intake when reviewed rules change

Set `intake.reader.reviewed_rules` to the absolute path of an existing
knowledge store. Keep `intake.reader.root` and `intake.reader.revision` set
to the pinned reader checkout and revision.

Gap intake includes the current reviewed roster digest in its batch,
read cache, and failure keys. A roster change makes intake pending even
when the part files and ranking inputs are unchanged. `Current.json`
records the digest in `reviewed_roster_sha256`. Profiles that omit
`reviewed_rules` retain their existing keys and pointer fields.

To add an existing owner-evaluated candidate, use [blind rule submission](BlindRuleSubmission.md).
Set `reviewed_rules` to the `Knowledge` subdirectory of the rule-chain store.

Before ranking, intake requires the digest in
`Output/Documents.json` to match the digest it surveyed. Before publishing
or reusing a batch, intake freezes the roster from the locked knowledge
snapshot and holds the knowledge and gate history read locks through the
batch rename and `Current.json` replacement. A withdrawal committed before
this snapshot changes the digest and holds the attempt. A concurrent withdrawal
can commit after the pointer is written, at which point its new digest makes
intake pending again. An empty intake uses the same publication guard before
removing retained part copies.

An offline process smoke used a temporary SQLite knowledge store and
synthetic reader and ranking processes. It verified legacy reuse,
knowledge-only wakes, read cache isolation, missing receipt rejection,
roster drift rejection, retries after a roster change, and empty intake.
`CheckGapIntake.py` also covers a separate SQLite process attempting to
commit a withdrawal while the empty reviewed pointer is being published.
Execution of that added case is pending.
The smoke establishes intake behavior only. Native CAD acceptance requires
separate measured evidence.

[Unchanged wakes preserve the intake pointer](StableIntakePointer.md).
