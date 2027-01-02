# A supervisor exit can leave a stale worker state

During a Windows restart check, the replacement supervisor exited while the
last published state still showed a running worker. A partial status file
remained. The old check waited up to ten minutes for the worker to settle
and discarded the child error stream.

An open reader can prevent replacement on Windows. Even a handle opened
with delete sharing reproduced error 5 when replacing the destination in a
temporary directory. The cause of the original exit was not recorded.

Check the launched process while waiting for progress. Retain the exit code
and the tail of its error stream on failure. Read worker status only once
the gap queue has no outstanding action. Keep the final process identity,
charge and retry checks separate from the progress wait.
