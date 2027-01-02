# Bound SQLite waits during advice test cleanup

The [advice polling scenario](../../../../re/automation/CodexAdvice/PollSmoke.py) registers 1,000 waiters across four processes.
After each process reports 1,000 read-only observations, all four release their waiters concurrently.
That burst of durable writes can exceed the usual five-second wait for a writer lock.

Each worker writes its report to a private file before publishing the final name.
This keeps the parent from [reading a report during the write](../../../Gotchas/Research/Supervisor/Runtime/AdviceIdleReportPublication.md).
After the parent signals `AllowLeave`, each producer sets a 20-second SQLite busy timeout on its own connection.
The parent still requires each producer to exit successfully and now checks that the waiter table is empty.
The production timeout, admission deadlines, idle polling checks and separate delayed-writer scenario are unchanged.

## Verification

Run `uv run --locked python re/automation/CodexAdvice/PollSmoke.py --directory "$work"` on POSIX with `work` set to a fresh, empty directory.
The [complete suite](../../../../tests/Research/Coordination/AdvicePollTests.py) runs this process with a 120-second limit. It uses a disposable provider and makes no live calls.

On macOS with Python 3.14.6 and SQLite 3.53.1, an independent connection held a writer reservation until six seconds after `AllowLeave`.
Under that probe, the [original fixture](https://github.com/TryUniCAD/Kit/blob/bafad4f74ef4f78956a3188e0bf88e1811b7c584/re/automation/CodexAdvice/PollSmoke.py) failed at the same [cleanup boundary](../../../Gotchas/Research/Supervisor/Runtime/AdviceCleanupContention.md) as the queue candidate.
The repaired scenario passed both with the reservation and without it. Each run recorded 4,000 idle polls, zero idle write transactions or mutations, zero remaining waiters and two charged requests.
The separate late caller expired without dispatch. A 21-second hold still failed cleanup with a lock error.
After atomic publication, an independent reader parsed all four reports on the first open in both the six-second and 21-second probes.
On Python 3.11.15 and 3.14.6, all 12 focused cases passed on each interpreter, covering this scenario, installed first use, API metadata and CLI versions.
