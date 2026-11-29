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
New view pressure, tampering and symlink outcomes remain to be verified.

Owner: jdharcourt. Agent: T3 Code Codex session `d4a0abca-0c36-4016-86a6-6e5046edcfe1`, gpt-6.1-sol high. Runner: OpenAI.
Branch: `t3/unified-cad-pr-review`. Dependencies: existing `ReviewerCoverage` infrastructure and the separately owned queue repairs in PR #413.
Status: active. Exit: exact byte reconstruction and refusal scenarios, current-head CI and configured approval.
Native project synchronization is unavailable because the available credential lacks project scopes.
Remote CI, review, native queue acceptance and protected deployment remain separate pending stages.
