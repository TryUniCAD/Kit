# Typed research investigator

The research investigator makes iterative model decisions through a typed host tool broker.
It can inspect source, group retained decoder failures, request supported native controls, and run deterministic correlation.
It stages source edits in a separate proposal worktree.
Decoder verification uses the existing isolated saved-file replay and a donor-pattern scan.
Repair publication requires current verification and a maintained change entry.

Use `kit research --root CHECKOUT investigator --config PROFILE run`.
Use `status` to inspect the saved process identity and last completed action.
Use `pause` to request draining without deleting evidence.
Use `resume`, then `run`, to continue against the same immutable profile.
`run --steps N` supplies an operator boundary for process checks.

The private profile contains schema version 1, controller and native revisions, native root, host configuration, output directory, shared ledger, pinned catalogues, image, model, effort, objective, authorization, and no-progress limit.
Each catalogue descriptor supplies `report`, `sha256`, `store`, and `plan_sha256`.
The latter pins the bytes of its adjacent `AuthoringPlan.json`.
The result must also bind that plan's `inputs_sha256`.
Keep the profile and all generated evidence outside tracked source.

Authorization records contain `mode`, `total_calls`, `basis`, and `approved_at`.
Unlimited authorization requires an explicit operator basis and a null call limit.
It creates a separate journal entry and preserves every earlier reservation.
Each decision saves its charge before transport, provider input, response, action intent, and tool result.
An interrupted request or uncertain action stops for inspection instead of repeating an external side effect.
Repeated unchanged actions stop further spending.

Model input contains sanitized source excerpts, opaque evidence identities, and selected numerical comparisons.
Raw CAD files, streams, private paths, credentials, and vendor software remain local.
The model has no direct shell or MCP execution.
The host broker executes the actual requested tools and feeds their results into later decisions.
Native execution uses the separately pinned trusted checkout and existing exclusive controller ownership.
Proposed collection code never executes on the native host.

Scalar correlation currently requires three independently measured primary extrusion depths.
One control is withheld from discovery.
Other native scalar adapters remain explicit missing capabilities.
P05 authoring is excluded.
REA CLI 6.7.0 is installed on the checked host.
The investigator lacks a target-bound loader adapter and authenticated loader evidence.
Correlation does not confirm format rules or establish native conversion acceptance.
Offline qualification does not establish full portable semantics.

Eight process scenarios passed at `f8cd14609` in 96.06 seconds on the pinned Python 3.14 image.
They cover real CLI transport, restart, cumulative charges, privacy, isolated edits, pause/resume, ancestor-link refusal, and no-progress stopping.
The provider fixture is a separate process and does not establish a successful AI decision.
Retained evidence admitted 89 native-verified cases across 17 feature labels.
The selected move-body replay produced 52 failure groups.
Existing boss samples correctly refused correlation because three comparable native depth controls were unavailable.
The final implementation revision `79d854f77f58efdbfeb60a9016abadd98c4fa191` passed the same process suite in 93.81 seconds.
A live GPT-6.2-Sol decision executed the actual failure-group tool and returned 50 groups.
Its charge, response and tool-result hashes are recorded in [the evidence receipt](../../../../re/automation/Acceptance/ResearchInvestigator/Evidence.json).
The initial run paused for the metadata revision; the local handoff records the final-head restart.
Remote CI, configured approval, and merge-queue acceptance remain separate requirements.
