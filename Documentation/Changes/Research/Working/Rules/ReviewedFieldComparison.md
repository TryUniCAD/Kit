# Reviewed fields in original part comparisons

Enable [reviewed intake](ReviewedGapWorkers.md) and inspect the
[original replay report](ReviewedOriginalReplay.md) after the rule roster
changes. Each compared source now carries previous and current
`reviewed_fields`. Each side records feature timeline digests before and
after rule application, with the rule identity, owner, field path, application
state and value digest for each reported field. The comparison holds if the
timeline already differed before applying the rules. Duplicate source bytes
with different field evidence are unavailable for comparison.

Use `timeline_changed` to distinguish an actual change in timeline content
from a roster change that only reports agreement. A difference alone cannot
identify a cause or award repair credit. Receipts describe the working
reader's observations and remain subject to its trust boundary. Older runs
without the baseline timeline digest require a fresh read.

On Windows at f8b297cfa7, four controller wakes over the P03 training part
with an empty store followed by a rejected synthetic candidate produced
two rankings, stable repeat wakes and the same feature timeline on both
sides. No field was applied. A separate synthetic direction run exercised
field application and refused stale publication after withdrawal. Neither
check establishes independent validation or native acceptance.
