# Authorized review spending limits

The owner authorized up to $1 per review and $40 per UTC day across all review workers on 2026-11-30. This supersedes the earlier $0.25 per-review and $8 daily limits. The registry now sets `ReviewBudgetCents` to `100` and `DailyBudgetCents` to `4000`. The $0.20 target remains unchanged.

The existing serialized reservation and settlement ledger still counts shared spend and in-flight reservations. These are API-equivalent estimates, not a billing guarantee. No model, source-coverage, native approval, CI or queue acceptance requirement changes.

The limits become effective only when this registry revision is deployed on trusted main. Stopped reviews need a fresh authorized mention after deployment. Existing review and daily spending records remain intact.

Verification: both values satisfy the existing reservation boundary `1 <= review <= daily <= 10000`. Current-head PR CI and configured approval remain pending. The previous current-head approvals stopped at the old spending limit; a stopped or neutral review remains unapproved.

The bootstrap also carries the shared inherited security and integration repairs required for a native queue candidate: stdin/fixed paths for the legacy subprocess, exact public slot-name validation, the configured service-tier fixture, empty rejected-authentication output handling, and freshly generated planning outputs. These are the same bounded repairs carried by PRs 403, 404 and 405; no native CAD implementation is imported. [Repair evidence](../../Ci/NativeDispatchQueueSecurity.md).
