# First successful rule replay covered one original

## Expectation

A completed offline rule job covers the ranked usable originals for the gap.

## Actual behavior

Before the coverage change, the worker returned `completed` as soon as replay closed the gap on one original.
The result's reason identified that source. Later sources were skipped.

## Workaround

For historical results, use the named original as the scope of closure.
For new results, inspect `OriginalReplays.json` and check for outstanding sources.
See [rule replay coverage](../../../../Changes/Research/Working/Rules/RuleReplayOriginalCoverage.md).
