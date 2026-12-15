# Predicate commands need an independent trust decision

The reduction CLI accepts an argument vector for a research predicate. Passing an argument vector without a shell avoids shell interpolation, but it does not authorize the program or its arguments. The Python security preflight for [PR #612](https://github.com/TryUniCAD/Kit/pull/612) reported this command selection as uncontrolled.

Set `KIT_RESEARCH_PREDICATE_ALLOWLIST` to an absolute path to an operator-controlled JSON file listing exact approved command arrays. Protect the file and approved executables from the caller whose input is being checked. The allowlist is not a sandbox: an approved program can perform any action available to its operating-system identity. Shell executables are refused. Current-head security verification remains required.
