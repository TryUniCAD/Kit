# Stable gap intake pointer

The gap controller skips replacement of a regular Current.json when its
canonical content matches the proposed record. Empty folders and existing
batches use the same check. A change to source membership, held input,
reviewed rule digest, replay evidence or batch still publishes atomically.
No configuration change is required.

A Windows controller process at 556f8ace06 read P03 in a private folder
and repeated each wake. The pointer timestamp stayed fixed across unchanged
wakes and changed after a knowledge-only update. Both rankings remained
usable. No live dispatcher was interrupted or restarted.

This removes one source of redundant [custody checks](../../../../Gotchas/Research/Working/Rules/IntakePointerTimestamp.md).
It does not establish the cause of a particular database lock.
