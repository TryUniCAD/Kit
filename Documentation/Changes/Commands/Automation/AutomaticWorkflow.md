<!--
SPDX-License-Identifier: MIT
SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
-->

# Automatic workflow commands

Run a format catalogue with one command:

```sh
kit run solidworks
kit run fusion
```

Saved user presets retain precedence.
Without a preset, Kit uses the trusted checkout and its corresponding planner catalogue.
`KIT_RESEARCH_CHECKOUT` selects a checkout explicitly.
Otherwise, Kit searches the current directory and its parents, then the editable CLI checkout.
The selected checkout must contain the SDK, Git metadata, and the catalogue runner.
An installed wheel outside a research checkout still needs a configured research checkout.
Each invocation writes to a new directory below `~/.kit/Runs`.
The command returns the existing runner status and prints the result path.
Use `--max-seconds`, `--directory`, and other existing runner options when needed.

The existing controller schedules supported deterministic tasks and retains blocked scopes.
Native authoring and verification use existing host presets and application availability checks.
These shortcuts do not create missing feature recipes or qualify unfinished writers.
An unavailable CAD API remains visible in the report.
Incomplete catalogue coverage retains exit status 2.

## Compare decoded folders

```sh
kit compare "/path/to/SolidWorksDecodes" "/path/to/FusionDecodes"
```

The two arguments are folders containing decoded `CadDocument` JSON exports.
Files pair by matching relative paths within each folder.
Kit writes a fresh report directory below `~/.kit/Comparisons` and prints its path.
Both inputs remain unchanged.
The default geometry unit is millimeters, matching the default neutral model unit.
Use `--unit` or both side-specific unit flags when exports use other units.
When a folder contains `document.json`, Kit checks both complete trees before selecting that filename recursively.
Only bounded untyped `receipt.json` and `summary.json` sidecars are omitted automatically.
Mixed layouts, tagged sidecars and other JSON names require an explicit `--pattern`.
Otherwise, Kit selects JSON exports by relative path.
Use `--pattern` to override selection.
Comparison equality remains separate from export eligibility and native acceptance.
The existing comparator retains unresolved evidence and qualifies unified exports independently.
Exit 0 means equal observed graphs, 2 means differences, and 1 means a command or input error.
Use `kit compare --help` for optional output, unit, pattern, tolerance, and checkout settings.

## Verification

Process checks cover real catalogue startup for both formats without saved presets.
Comparison checks cover equal exports, differing exports, missing folders, and input preservation.
Existing saved-default and comparison process checks remain part of the complete suite.
Native application acceptance is outside this CLI startup change.
See [native host automation](AutomaticNativeHosts.md) for cross-platform dispatch and required live PR checks.

Task `CliAutomaticWorkflow` is recorded in the planning links on branch `codex/automatic-kit-run-upstream`, delivered by [PR #457](https://github.com/TryUniCAD/Kit/pull/457).
The [integration record](AutomaticWorkflowIntegration.md) identifies the conflict repair and its verification boundary.
The [mixed-layout guard](MixedComparisonLayouts.md) prevents implicit omission of differently named exports.
Native project synchronization and remote acceptance remain pending.

Comparison discovery and environment-selected checkout boundaries are described in
[the path security repair](../../Ci/Testing/PathSecurityPreflight.md).
