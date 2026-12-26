# Writer replay needs a pinned patch tree

Replay must run the same candidate source that the patch will deliver.
The Git index and the qualification directory can change independently.
Reading both during separate steps can associate the replay result with a different set of bytes.

Use [sandboxed writer contract replay](../../../Reference/Research/Writers/CodecWriterQualification.md#qualify-and-replay-a-supplied-candidate).
It verifies the proposed Git tree against the supplied source and generated contract before replay.
The verified tree supplies both the replay modules and the published patch.
