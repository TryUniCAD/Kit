# CodeQL clears Python paths only after normalization and a prefix check

A runner variable such as `GITHUB_OUTPUT` or `RUNNER_TEMP` might seem trustworthy in a workflow script.
With `threat-models: local`, CodeQL treats every environment variable and argument as untrusted.
`py/path-injection` flags each file operation on such a path.
Merge-group runs did not show the review-script findings, but full merge-queue audits of `main` did, for example [run 46202395085](https://github.com/TryUniCAD/Kit/actions/runs/46202395085).

The Python query accepts a path only after a normalization call such as `os.path.realpath` followed by a guarding `startswith` check.
The integrated runtime canonicalizes symlinks through `Security.ResolveSafe` against fixed roots. A lexical prefix check alone is not a complete filesystem containment barrier.
The query does not check where the prefix comes from, so a root taken from `RUNNER_TEMP` clears the alert without containing anything (`RUNNER_TEMP=/` accepts every path).
Derive roots from trusted state, such as the script's own checkout and the runner layout beside it, and fail closed when the environment disagrees.
Command-line injection has no such guard: only constant comparison or a modeled barrier on a strict allowlist validator clears it.
Register any new validator in `PythonModels.yml` and in the barrier inventory in `tests/Policy/CodeqlPolicyTests.py`.
Do not suppress or filter the query.
See [the repair](../../../Changes/Review/Runtime/ReviewScriptCodeqlAggregation.md).
