# Merge permission authorization

## Behavior

An explicit merge request from a user with verified repository merge permission
authorizes an agent to enroll the selected pull requests in the queue, enable
auto-merge, or merge them. Previously only a verified repository administrator
could authorize this.

Agents verify the requester's GitHub identity and current permission on the base
repository. The `write`, `maintain`, and `admin` roles qualify, subject to live
branch rules. Custom roles need their effective merge capability verified.

## Limits

Every check, configured review, conflict check, and merge-queue acceptance gate
still applies. The request grants no platform permission. It does not authorize an
admin override, which the previous rule allowed for administrators. An
implementation request or an open pull request alone does not authorize merging.

## Rollout

Changing who can authorize merges needs a decision from a repository-policy
administrator. The administrator-only rule stays in force until this change is
merged. It was removed from #611 after review so that it could be decided here.

## Verification

On 2026-12-24 the GitHub collaborator-permission endpoint returned `write` for
`Stephen316`, who requested this change. GitHub settings are unchanged.

[Agent rules](../../../AGENTS.md#repository-workflow)
