# Verify format discovery across the SDK and CLI

## Behavior

`kit formats FORMAT` reports whether the registry accepts the requested identifier or alias for reading and writing.
The primary identifier, name and extension lists still describe the adapter.
The complete catalogue and JSON list structure remain unchanged.

For example, `solidworks.sldasm` selects the assembly reader. The same adapter writes only bounded parts.
The [earlier lookup](../../../Gotchas/Commands/FocusedAliasFlags.md) reported the part writer's availability for the assembly alias.
Both directions accept the Fusion alias `f3d`.

## Use

With the [installed CLI](../../../Tasks/CommandLine.md#find-a-format), compare the catalogue with a focused query.

```sh
kit formats --json
kit formats solidworks.sldasm --json
kit formats f3d
```

In the locked development environment, run the two compatibility modules offline.

```sh
uv run --no-sync python -m pytest tests/Convert/Commands/Discovery/FormatInventoryTests.py tests/Convert/Commands/Discovery/SupportMatrixTests.py
```

The [inventory check](../../../../tests/Convert/Commands/Discovery/FormatInventoryTests.py) compares public discovery and registry lookups with installed JSON and text reports.
It checks each primary identifier and alias in a temporary directory.
The [matrix check](../../../../tests/Convert/Commands/Discovery/SupportMatrixTests.py) compares registered extensions and aliases with the [support matrix](../../../Reference/Operations/SupportMatrix.md).
It also checks all 81 ordered route cells across the nine roadmap families.
The conversion contract preflight runs both modules. The complete candidate suite retains them through its normal planner, shards and report.

## Evidence and limits

At main `7034e58a5500b78d31d88c7cb1ba30f018397d9e`, the installed CLI listed five primary identifiers and two aliases.
The registry refused the assembly writer, but the focused report returned `write` true.
At [`21704e4ad`](https://github.com/TryUniCAD/Kit/commit/21704e4adbf5da29a439df837a9ecaa7e594309f), 16 installed CLI invocations succeeded from an empty directory on Python 3.14.6.
The two catalogue reports and both reports for each of the seven names left stderr and the directory empty.
The corrected CLI returned `read` true and `write` false for the assembly alias in both output modes.
The part identifier and Fusion alias retained both directions.

The [pytest configuration](../../../../pyproject.toml#L63-L68) collects `Check*` functions in `*Tests.py` modules.
The [shared fixture](../../../../tests/conftest.py#L27-L41) supplies `TmpPath`.
The [PR preflight](https://github.com/TryUniCAD/Kit/actions/runs/52370680610/job/161985869475) recorded `SupportMatrixTests.py::CheckMatrix` and `FormatInventoryTests.py::CheckInventory` as passed among 83 cases.

The [B01 register](../../../Maintenance/ConversionBacklog.md#b01-formatverification) tracks the delivery and revision evidence.
These checks do not test files, promise vendor versions or establish native opening, editing or conversion acceptance.
