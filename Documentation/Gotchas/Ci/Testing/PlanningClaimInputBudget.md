# Planning claim input budget

## Expected behavior

A new planning claim should retain complete reviewer inputs and reproducible generated views.

## Observed behavior

PR #531 initially expanded `Documentation/Planning/Links.json` to 160625 bytes.
The reviewer process compatibility check reported `input_complete: false` in its generated-budget scenario.
The remaining 74 process checks passed.
See [the failed job](https://github.com/TryUniCAD/Kit/actions/runs/47582163409/job/145868947212).

## Workaround

Keep the task summary concise in `Links.json`.
Retain the complete scope, ownership, branch, delivery, evidence, and exit requirements in the linked owning source.
Do not raise reviewer input limits or weaken the completeness assertion.

The correction reduced the formatted source to 159950 bytes and regenerated all 19 planning views.
The local freshness check passed; the remote process check must verify the repaired revision.
