# The advice polling parent can read an empty idle report

## Expectation

When `Idle0.json` appears, the parent can read the first producer's completed report.

## Observed failure

During the merge of [#960](https://github.com/TryUniCAD/Kit/pull/960) into [#951](https://github.com/TryUniCAD/Kit/pull/951), the Python 3.11.15 process check failed while reading an idle report.
The [producer](https://github.com/TryUniCAD/Kit/blob/5eca3c939f0b0a69c1bd3f7ddc364810ff6fb40d/re/automation/CodexAdvice/PollSmoke.py) created the final file before writing the JSON.
The parent saw the path and the parser found no value at the first character. The parent had yet to allow waiter cleanup.

## Workaround

Use [the session writer](../../../../../re/automation/Sessions.py) to write and close a private file in the same directory, then replace the observed path atomically.
The parent still reads each report immediately and rejects malformed JSON.
See the [polling check](../../../../Changes/Research/Advice/AdvicePollCleanup.md#verification) for the process verification.
