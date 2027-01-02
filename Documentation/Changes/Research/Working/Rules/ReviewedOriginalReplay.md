# Original part replay after rule changes

With [reviewed intake](ReviewedGapWorkers.md) enabled, the controller compares
consecutive rankings when the reviewed rule digest changes. No extra command
is needed. Inspect `original_replay` in the intake state’s `Current.json`.
For a compared pair, the named file lives in the current batch directory.
Check its SHA-256 against the pointer before interpreting it. The comparison
is retained with the batch under the existing pruning policy.

The first wake records a baseline. Later comparisons require the same
nonempty source hashes, runner and ranking inputs, matching reader pins,
complete strict evidence and matching grouping rules. An incomplete pair
leaves a held diagnostic without stopping other eligible work. Quarantined
or holdout entries are ineligible. A repeated wake keeps the prior comparison
and holds it if its file disappears or changes.

The report separates disappeared, moved, added and refused findings per
original. Disappearance may reflect missing evidence. The report never
awards repair credit, validates a rule or establishes native acceptance.

A private Windows controller at d36019b76b read the P03 baseline twice per
roster with no workers configured. Adding a rejected candidate changed
the roster alone, triggered a fresh read and produced a comparison with
zero disappeared, moved, added or refused findings. Repeated wakes kept
the pins. No unseen files or real rule improvements were evaluated.

See [reviewed field comparisons](ReviewedFieldComparison.md) for per-source timeline evidence.
