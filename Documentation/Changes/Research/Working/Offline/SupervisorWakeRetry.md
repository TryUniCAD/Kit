# Repeat a failed gap wake

One brief file fault could stop the offline queue until somebody restarted it.
The supervisor now repeats the wake, and the report writers wait for the file.

## Behavior

- `GapProgress.py`, `ReaderStopWorker.py`, `TypedStops.py` and `RuleGate.py` retry
  replacing a file for about two seconds when another process has it open. Windows
  reports this as error 5 (access denied) as well as 32 or 33. Before, error 5 was
  raised at once, and `RuleGate.py` did not retry at all.
- `SuperviseResearch.py` repeats a wake that exited with an error. It waits 30
  seconds, doubling for each repeat up to 32 minutes. A wake that succeeds, or a
  changed input, resets the delay. Before, it held the queue for good once its
  single recovery was used.
- A repeated wake still obeys the stop marker, and worker attempts are still
  counted by `GapProgress.py`, so a repeat does not grant a worker more attempts.

## Verification

`CheckGapSupervision.py` blocks the report through several wakes, then frees it and
requires the queue to finish without a restart.

## Limitations

- A permanent fault, such as a missing disk, is repeated every 32 minutes until it
  is fixed or the supervisor is stopped. The status stays `held` between repeats.
