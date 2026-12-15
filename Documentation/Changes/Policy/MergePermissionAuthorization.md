# Merge permission authorization

An explicit merge request from a verified user with repository merge permission
authorizes agents to enqueue or enable auto-merge after all applicable
pre-enrollment checks, configured reviews, and conflict checks pass. Merging
requires every applicable native queue acceptance gate to pass. The request
remains valid through scoped repairs.

Verify the requesting GitHub identity and current permission on the base
repository. Standard write, maintain, and admin roles qualify subject to live
branch rules. Custom roles require verification of their effective merge
capability. The AGENTS.md rule takes precedence over administrator-only
authorization wording in linked guidance.

GitHub protections and enforced tool approvals govern each action. An explicit
request supplies workflow authorization and grants no additional platform
capability. Administrative overrides retain their separate platform requirements.

## Verification

The GitHub collaborator-permission endpoint returned write for Stephen316 on
TryUniCAD/Kit on 5 December 2026. Reviewed the AGENTS.md diff against current main
and checked whitespace with git diff --check. This documentation change supplies
no PR readiness or merge-group acceptance evidence.

[Agent merge authorization](../../../AGENTS.md#repository-workflow)
