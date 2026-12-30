# A backup of a damaged installation can replace the good one

A runtime backup copied the files that existed. After a loss of `GapRepairBudget.json`, the next scheduled backup was complete by its own manifest, but it did not contain the budget. The journal then named that backup, and a later restore accepted the missing budget as an unused one.

A manifest proves the bytes that it lists. It does not prove that nothing is missing. Compare a new backup with the last intact one before it takes its place. Do not compare job rows of the ledger, because `GapProgress.py` retires old jobs. The `events` table only grows, so its last recorded row is a reliable check.
