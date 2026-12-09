# Resumable investigator source preparation

The investigator records its pinned Git revision, branch, repository and worktree before preparing source. A supervised retry can finish an interrupted checkout from that journal. Sparse index preparation and checkout have a 600-second limit. Other investigator Git commands retain their existing limit.

The retry verifies worktree ownership and checks for unrecorded or prior proposal edits. It materializes missing tracked files without forcing a checkout. Previously completed worktrees retain their checkout receipt and existing proposal edits. An unfinished worktree without the matching journal requires local inspection.

The process regression runs a real Git smudge filter in a supervised worker, interrupts the worker during materialization, and checks that the same job completes in its second attempt with both source and documentation present and zero model requests.
