# Reconcile review security and aggregation coverage

PR #412 now uses the deployed `Security.ResolveInput`, `ResolveChannel`, `ResolveSafe` and `CheckRoute` implementations from main `78a22a3df6eafb54b6b2eba36e462bbec9e8f27c`. Its earlier competing TrustedPath and ApiRoute helpers are removed. This preserves the default branch's canonical symlink containment, admitted-mention requirement, validated model/service arguments, complete context fitting and current process signatures. The CodeQL models retain the canonical barriers; no lexical containment helper is promoted to a complete path barrier.

The production route inventory explicitly sends encoded `#` and `%` branch names through the actual ApiCall process. They are valid Git names and reach the recording API executable unchanged. Traversal, encoded traversal, encoded separators and option-like repository values remain rejected before process launch. The runner-layout process fixture now checks the fixed-root channel policy, workspace-owned credentials, current model configuration, named-container contract and refusal of an external authentication-directory symlink. It does not assume that arbitrary RUNNER_TEMP values define trusted roots.

The aggregation fixture still supplies failed automated-review workflows while excluding them only from the expected CI reports, keeping review outside the allowlist. Existing account-admission and generated-source controls remain enabled.

Task `ReviewSecurityIntegration`, bounded owner jdharcourt through this Codex follow-up, delivery `fix/review-latent-codeql-aggregate`. Depends on the deployed reviewer security implementation; PR #411 separately supplies the shared container-smoke flag builder. No model, gate, scanner or suppression is weakened.

## Verification

All 28 real review route, channel, layout and CodeQL policy checks passed in 4.71 seconds on Python 3.14.7 and pinned Node 22.22.0 before final documentation grouping. The tests use real reviewer processes with recording external executables; they do not establish hosted model acceptance. Current-head remote CI, configured review, security scans and native merge-queue acceptance remain pending. The actual Docker container smoke remains assigned to the existing merge-group suite because this host has no Docker daemon.

The earlier [audit run 46210048376](https://github.com/TryUniCAD/Kit/actions/runs/46210048376) passed the listed CodeQL and suite checks at historical revision `ed73abc`; it does not establish acceptance of this integrated head.

See [the route-name gotcha](../../../Gotchas/Review/Context/EncodedBranchNames.md), [Python path barriers](../../../Gotchas/Review/Context/PythonPathBarrier.md) and [dispatcher aggregation](../../../Gotchas/Review/Runtime/DispatcherAggregation.md).
