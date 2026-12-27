# Isolated Python scripts cannot import adjacent helpers automatically

## Expectation

A script launched with `python -I` can import a helper next to itself.

## Observation

Isolated mode omits the script directory from the import path. The recovery rehearsal failed before processing its inputs when it relied on that implicit path.

## Workaround

Add the resolved script directory explicitly before importing the adjacent preflight helper. This keeps the operator's `-IB` invocation usable without enabling the caller's working directory or environment imports.
