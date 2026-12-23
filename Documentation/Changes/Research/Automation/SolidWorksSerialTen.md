# Ten serial SOLIDWORKS research runs

Task `SolidWorksSerialTen` executes ten depth variations of the supported cold line-loop blind-boss workflow.
Stephen316 / Codex `/root` owns the bounded research campaign.
The immutable runtime combines these dependencies:

- Main `c1dc7a0f593939302bd40912c0a3aedcaec06d4e`.
- Resident-reader PR #461 at `f5edb8aeabaff0abcf641a05a1f760ecf15d3edf`.
- Semantic-reader PR #459 at `a9783984e21c62b9bd07537570a479d4dfa9f6ee`.

The tested runtime is `1940c5dbc6ca110be8a48e783889ff5ecdf0d4a5`.
The [campaign record](../../../../re/solidworks/measurements/2026/SerialTen20261203/README.md) retains exact outcomes and archive hashes.

## Procedure

Use the archived script from its pinned composite runtime with Python 3.14 and the locked `pywin32` dependency.
The campaign record supplies the replay path.
The script requires licensed SOLIDWORKS and its standard English part template.
It retains the existing shared native mutex and fresh-process verification.
Output goes to a new `.rescratch/SerialTenAttempt03` directory.
Existing output is refused.

Each run finishes before the next starts.
One resident reader decodes the pinned Kit-generated seven-line source once per run.
Each run then performs these operations:

1. Independently build matching original and edited controls through SOLIDWORKS sketch and extrusion APIs.
2. Generate original and edited candidates through the existing encoder pipeline.
3. Compare all four models through the existing native verifier, between healthy controls.
4. Change each driving depth, save its file, and compare its fresh-process reopen.
5. Check native volumes, centers and topology against independent polygon calculations.
6. Attach generic measurement receipts without changing qualification flags.

## Limits

The writer input is a Kit-generated cold part, rather than an arbitrary vendor-saved part.
Native authoring and vendor-saved readback have separate observations.
Successful bounded generation does not establish wider feature support, portable completeness, exact SDK publication, PR readiness or merge-group acceptance.
Original qualification markers remain intact.
Proprietary executables, templates and interop assemblies remain outside the repository.

The existing [GitHub project](https://github.com/orgs/TryUniCAD/projects/1) and [planning links](../../../Planning/Links.json) track the campaign.
An execution checkbox records a finished test, including a failed test.
It does not mark a feature or conversion route complete.

## Project automation boundary

Main already contains agent project-selection instructions and planning import helpers.
The importer reads generated repository planning records and initializes missing native statuses.
It preserves existing In Progress and Done values.
The deterministic decoder selects explicit files or catalogues.
No checked-in dispatcher selects its next GitHub project scope and marks completion from qualified decoder receipts.
The current campaign uses a fixed supported model, rather than automatically selecting ten project scopes.
See the [existing agent procedure](../../../Planning/AgentWorkflow.md).

The existing GraphQL and REST helpers successfully read the live project with the authorized CLI login.
A read-only importer comparison preserved the running campaign's In Progress state.
The existing helpers subsequently filled only its missing planning metadata, with verified readback.
The campaign archive retains both observations separately.

## Findings and recovery

Campaign preparation initially selected a datum record before the boss.
It now uses the existing cold-source reconstruction to select the supported modeled input.
See [cold archive feature order](../../../Gotchas/Research/Automation/ColdArchiveFeatureOrder.md).

The campaign retains saved native edits before measurement cleanup.
See [failed edit retention](../../../Gotchas/Research/Automation/FailedNativeEditsNeedRetention.md).
Tests preserve every failed and unavailable check.
Execution continues after a finished failed comparison only when both batch controls remain healthy.

Native-built polygon controls reproduced saved-edit reader failures.
See [the saved polygon projection gap](../../../Gotchas/Conversion/Solidworks/Inspection/SavedPolygonEditLosesTypedProjection.md).
Deterministic inference recovered an exact scalar but produced no verified public-reader patch.
That research result does not repair the failing qualification.

The requested project check confirmed [the import and dispatch boundary](../../../Gotchas/Planning/ProjectPlanningImportDoesNotDispatch.md).
The GitHub assignment response also supplied a replacement opaque node identifier.
See [assignee identifier migration](../../../Gotchas/Planning/GitHubAssigneeNodeIdMigration.md).

## Verification

The native preflight passed at composite revision `d86620fc5070423e089d08db4a3eb36d8d008ff8`.
It measured one healthy control on SOLIDWORKS API build `34.4.1`, with zero retained documents.
The campaign record distinguishes completed execution, passing measurements, failing semantics and unperformed publication gates.

## Conflict repair on 4 December 2026

Integrated main `8c1b6e8c5aee5a0190730d8507cdb34f1739e17b`, preserving both planning histories and the original bounded implementation. Refreshed the live PR inventory and regenerated all planning views from the combined sources. The UTF-8 generation and deterministic freshness check passed. Native project Status, Agent, Runner and delivery were synchronized and read back. No local tests or fresh CAD qualification were run for this planning repair. Current-head remote CI and configured review remain required; merge-group acceptance is deferred pending an administrator merge request.

The first repaired revision exposed the existing 160,000-byte complete-source review limit: its combined planning input exceeded that limit and the real reviewer compatibility process rejected incomplete input. [Complete historical observations](../../../../re/solidworks/measurements/2026/SerialTen20261203/PlanningHistory.json) now retain the unchanged integration object from main, with an explicit link from the task register. The regenerated source fits the existing limit, including the process fixture serialization. The generator, source limit, compatibility assertions and CI gates are unchanged. Fresh hosted process verification remains required.

## Integration after PR461 merged

Integrated main `d3430fa4d61ada0138ab85e0177536bb576bec3a` after the resident-reader delivery merged. Preserved the current main planning records and this PR's separate bounded scope. Complete earlier observations and conflict dispositions are retained in `re/solidworks/measurements/2026/SerialTen20261203/ConflictRepairs.json`. Regenerated planning views are verified against the combined sources; no fresh native CAD qualification is claimed. Current-head remote CI and configured review remain required.
