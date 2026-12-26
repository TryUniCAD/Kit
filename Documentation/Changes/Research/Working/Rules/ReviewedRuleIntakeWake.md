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
or reusing a batch, intake checks the current roster again. A mismatch
holds the attempt and preserves the previous current pointer.

An offline process smoke used a temporary SQLite knowledge store and
synthetic reader and ranking processes. It verified legacy reuse,
knowledge-only wakes, read cache isolation, missing receipt rejection,
roster drift rejection, retries after a roster change, and empty intake.
The smoke establishes intake behavior only. Native CAD acceptance requires
separate measured evidence.
