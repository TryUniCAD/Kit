# Exact reconstruction for generated planning views

Task `ReviewerViewCoverage` extends the existing trusted reconstruction path to `DependencyTiers.svg`, `Gantt.svg` and `Tasks.md`.
The two existing BoardData outputs retain their current behavior.
These views can otherwise be omitted when complete source collection reaches the encoded context limit.

Coverage requires the same trusted default revision, matching merge base, unchanged generator and remaining dependencies, and fully supplied changed inputs.
The host rebuilds the before and after output and compares the actual bytes with both Git objects.
An eligible filename or matching hash alone does not establish coverage.
Tampering, symlinks, stale bases, unsupported inputs and generator changes retain partial coverage and block automatic approval.
The source count, source byte limit, encoded context limit, score threshold and approval gates remain unchanged.

This bounded extension does not include PR #409's source retention implementation.
It does not close the parent `ReviewerCoverage` feature or claim native CAD acceptance.
The shared-suite process scenarios exercise real Git objects, the production context CLI and the unchanged default generator.
At candidate `c0d50ee691b72b30775e4a55680f13cebb3b9650`, Python 3.14.7 passed all ten process checks in 88.26 seconds.
The three new cases establish exact reconstruction under budget pressure and rejection of tampered and symlinked output.
The seven existing cases retain their checks for altered generators, unsupported inputs and stale bases.
Restoring only the original two-path eligibility list makes the new positive pressure scenario fail with incomplete coverage in 15.01 seconds; the repaired list was restored afterward.
Black, explicit Ruff, steering, strict Mypy and Pyright passed for the affected code, with the existing three Pyright configuration notices unchanged.
Planning generation and freshness passed with the locked environment.

An independent real-generator run rebuilt the three omitted views on PR #409's base `8e6feaca7855b83d9b916168739249e0e69d2ff4` and head `6d0b5ef0eaf6b7d86711422e63f6946a27efa4ac`.
It checked 28 dependencies, found only the two supported planning inputs changed, ran both builds successfully and compared all six resulting byte streams directly with their Git objects.
The [retained receipt](GeneratedViewReconstruction.json) records byte counts and hashes after those comparisons.
The live default branch still matched that base when checked during this task.
That independent execution does not establish bot input coverage, native approval or deployment.

Owner: jdharcourt. Agent: T3 Code Codex session `d4a0abca-0c36-4016-86a6-6e5046edcfe1`, gpt-6.1-sol high. Runner: OpenAI.
Branch: `t3/unified-cad-pr-review`. Dependencies: existing `ReviewerCoverage` infrastructure and the separately owned queue repairs in PR #413.
Status: active. Exit: exact byte reconstruction and refusal scenarios, current-head CI and configured approval.
Native project synchronization is unavailable because the available credential lacks project scopes.
Remote CI, review, native queue acceptance and protected deployment remain separate pending stages.
