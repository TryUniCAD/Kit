# Windows legacy comparison checkout depth

The current-revision comparison checks out the automation tree before
removing one script to exercise the CLI refusal. On a Windows worker,
placing that checkout under the nested test directory made Git reject
a [capture evidence path](https://github.com/TryUniCAD/Kit/actions/runs/53294510407/job/165046291693)
before the CLI ran.

Give the comparison checkout its own temporary directory under the system
temporary root. Keep the CLI working directory and all evidence paths
unchanged. The linked worktree must close before its parent is removed.

With Git long paths disabled on Windows, the nested checkout reproduced
the failure. Both comparison cases passed with the shorter checkout,
including worktree cleanup. The system temporary root must itself leave
enough space for the evidence paths.
