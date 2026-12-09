# Resumable investigator source preparation

The investigator records its pinned Git revision, branch, repository and worktree before preparing source. A supervised retry can finish an interrupted checkout from that journal. Sparse index preparation and checkout have a 600-second limit. Other investigator Git commands retain their existing limit.

The retry verifies worktree ownership and checks for unrecorded or prior proposal edits. If Git left the journaled branch before registration, the retry attaches it only when the branch points to the pinned revision and no other worktree owns it. Git preparation ignores inherited repository and index overrides. Sparse configuration uses a private worktree until the preparation journal marks the index ready. The subsequent checkout materializes missing tracked files without forcing a checkout. Previously completed worktrees retain their checkout receipt and existing proposal edits. An unfinished worktree without the matching journal requires local inspection.

Git can copy sparse patterns from the originating worktree. The investigator records the inherited pattern digest before installing its approved patterns in the new linked worktree. It refuses to replace metadata that differs from that journal pin.

The Windows process regression interrupts the same supervised job after Git creates the branch, during an actual sparse configuration checkout, and during canonical materialization. The fourth attempt completes with both source and documentation present, preserves the already materialized files and the external index sentinel, and makes zero model requests. The fixture also prepares two worktrees in parallel from the same Git repository.
