# Keep review path checks separate

The [JavaScript analysis on PR 765](https://github.com/TryUniCAD/Kit/actions/runs/51683230305/job/159763724647)
flagged a pattern that combined a workflow directory prefix and a registry filename suffix.
The suffix would also have raised reasoning effort for an unrelated copy of the registry.
Match the automation directories by prefix and the trusted registry by its full repository path.

The same run flagged two uses of a command-line directory in the scoped review fixture.
Resolve the registry and scripts relative to the fixture itself. Check the caller's path
against that fixed location before creating the temporary repository.
An isolated run with a different directory stopped before setup.
See [CodeQL local sources](../../Ci/CodeqlLocalSources.md).
