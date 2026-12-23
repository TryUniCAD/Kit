# Verify synthetic merges against the live target ref

The trusted PR aggregate now reads the target branch ref independently of the PR's cached `base.sha`. It requires an open unchanged PR head and target, verifies that the cached base is an ancestor of the live ref, and accepts only a two-parent synthetic merge containing the exact live base and event head. The verified base becomes the receipt's base revision. Missing merges, rewritten base history and changed targets still fail closed.

This fixes PR 516's repeated `CodeQL requires a verified current PR merge revision` error. Its PR metadata reported `179d35c4111fa27165e63144b8d0612d97cccef6` while main and the merge parent were `e5da87f8278de6ef42816b4a0abce9c71fdc6137`. Retrying the same event cannot reconcile those identities.

Verification uses a read-only real GitHub API smoke script in `re/PrMergeBaseRepair20261205/Verify.cjs` and JavaScript syntax checking. Remote CI and configured review remain required. No gate, security scan, review rule or queue requirement changes. This trusted-base repair must reach main before PR 516 can use it; code on PR 516 cannot replace its own trusted reporter.
