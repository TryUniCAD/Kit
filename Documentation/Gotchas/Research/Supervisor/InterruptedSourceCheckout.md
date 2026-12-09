# Interrupted investigator source checkout

A linked worktree can exist at the expected Git revision while Git is still materializing its tracked files. A process exit at that point can leave an incomplete worktree without a checkout receipt.

Resume through the investigator's matching source preparation journal. It validates the repository, branch and revision, checks for edits, and completes the sparse checkout using a private per-attempt index. Preserve older incomplete worktrees that lack the journal for local inspection.

The source preparation process regression interrupts a supervised worker while its Git smudge filter is blocked and verifies recovery on the next attempt.
