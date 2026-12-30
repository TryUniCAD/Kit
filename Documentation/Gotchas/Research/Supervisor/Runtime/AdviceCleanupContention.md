# Advice polling can pass before waiter cleanup times out

## Expectation

Once all four producers finish their idle observations, they can release their 250 waiters each and exit.

## Observed failure

[Linux shard 20](https://github.com/TryUniCAD/Kit/actions/runs/52614804994/job/162814897338) reached `AllowLeave` after all 4,000 read-only polls.
One producer then reported `database is locked` at `BEGIN IMMEDIATE` in `SharedBudget.leave`.
The separate delayed-writer case had yet to start.
Holding a writer reservation for six seconds during cleanup reproduced the failure locally. The runner log did not identify which process held the lock or for how long.

## Workaround

Apply the longer [SQLite busy timeout](https://www.sqlite.org/c3ref/busy_timeout.html) only to the fixture connections after the idle measurements finish.
Keep the four producers concurrent and let lock errors propagate.
Check both the empty waiter table and the retained charged records after all producers exit.
The [process verification](../../../../Changes/Research/Advice/AdvicePollCleanup.md#verification) includes a lock that outlasts the new timeout.
