# Field inference requires the locked development group

## Expectation

A working native-capture CLI can appear sufficient to execute an offline field-inference scope.

## Observed behavior

The inspected capture-only tool environment had no NumPy installation.
Its field-assessment worker failed with `ModuleNotFoundError: No module named 'numpy'` before any rescan could run.
NumPy belongs to the locked development dependency group; the CLI's development extra alone does not include it.

## Workaround

Use the repository's locked development group for field inference.
For an isolated environment, set `UV_PROJECT_ENVIRONMENT` to a task-owned path and run:

```powershell
uv sync --frozen --no-default-groups --extra dev --group dev --python 3.14
```

Invoke that environment's absolute `kit` path.
Preserve the failed run and use a fresh output directory for the corrected runtime.
