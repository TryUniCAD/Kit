# Reader and writer swarm delivery

## Behavior and scope

The implementation run `reader-writer-20261201-01` coordinates three independent work packages.
The [automation register](../../Reference/Research/AutomationSteps.md#a16-readerwriterswarm-reader-and-writer-implementation) records their owners, dependencies and exit conditions.
The [conversion backlog](../../Maintenance/ConversionBacklog.md#b08-readerwriterswarm) links the shared delivery.

SOLIDWORKS and Fusion workers own separate adapter changes.
A third worker owns shared conversion and native verification changes.
Each worker uses three direct subagents on `gpt-6.2-sol` with medium reasoning.
Every repository-changing agent uses an isolated worktree.

## Usage and coordination

Refresh the implementation PR and its owning evidence before taking follow-up work.
Preserve existing delivery ownership.
Record capture, decode, semantics, writing and native acceptance separately.
Use the existing research controller for exclusive vendor-resource leases.
The shared worker's native owner coordinates these resources for this run.

Update each task with its delivery PR, actual head and verification evidence.
Regenerate the planning views after changing the owning sources.
Use the existing shared merge-queue suite for integration and acceptance.

## Limitations

This record does not implement a CAD adapter or qualify a conversion direction.
Full lossless, parametric reading and writing remain subject to every CAD success criterion.
Measured subsets do not qualify arbitrary features, inputs or versions.
Production conversion must use no donor data or CAD runtime.
Implementation authorization does not authorize queue enrollment or merging.

Native project synchronization is unavailable through the connected GitHub tools.
The local GitHub CLI is not on the active shell path.
Repository claims remain explicit; no project update is claimed.

## Verification

The coordinator refreshed all available pull-request pages on 2026-12-01.
The collision snapshot retains fresh states and exact head/base revisions for its recorded deliveries.
The existing Python 3.14.6 interpreter generated all nineteen planning views.
The initial locale-dependent freshness check reported eight stale views.
Explicit UTF-8 mode resolved the mismatch; regeneration and freshness checks passed.
The [UTF-8 mode gotcha](../../Gotchas/Research/Planning/PlanningBuilderUtfMode.md) records the workaround.
Prettier 3.10.1 accepted all seven edited source files, and the whitespace check passed.
PR CI, configured review and merge-group acceptance remain separate pending gates.
Rendered and narrow-viewport documentation review remain unverified.
No new CAD application acceptance is claimed.

## Consolidated delivery and compatibility

The active packages are [shared PR #437](https://github.com/TryUniCAD/Kit/pull/437), [SOLIDWORKS PR #440](https://github.com/TryUniCAD/Kit/pull/440) and [Fusion PR #441](https://github.com/TryUniCAD/Kit/pull/441).
Superseded PRs #438 and #439 are closed after exact Git-blob preservation checks.
The user authorized pushes and requested larger coherent commits.
No merge, queue enrollment or auto-merge is authorized.

The [compatibility record](../../../re/automation/Acceptance/ReaderWriterSwarm20261201/Compatibility.json) pins three implementation heads, the composed source tree and report hash.
All 137 selected real SDK, CLI, registry and comparison integration checks passed in 263.29 seconds on native Windows.
No source conflict occurred, and the composed tree stayed unchanged through verification.
This result does not establish a merged revision, general native writing or cross-format acceptance.

The coordinator independently matched the four raw Fusion cuboid stage hashes and normalized receipt against the committed run record.
That result covers one exact same-format candidate and its independently driven height edit.
Broader native probes, source-free construction, complete source preservation, held-outs and configured approval remain unfinished.
