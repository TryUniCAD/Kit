# Independent account review slots

The protected reviewer supports one through fifteen independent credential streams.
Set repository variable `ACCOUNT_REVIEW_CAPACITY` after provisioning all enabled slots.
An unset variable retains the original single stream and lock.
Invalid capacities fail admission before account credentials are loaded.
Run numbers distribute requests round robin; busy slots queue independently.
This does not guarantee fifteen available hosted runners or increase account usage limits.

Slot one keeps environment secret `CODEX_AUTH_JSON` and concurrency group `account-review-auth`.
Slots 02 through 15 use distinct environment secrets `CODEX_AUTH_JSON_02` through
`CODEX_AUTH_JSON_15` and corresponding suffixed concurrency groups.
Each selected protected job loads its secret after acquiring its own lock and retains
that lock through credential persistence and publication.
Admission does not read account secrets. Persistence rejects secret names outside this pool.
Separate jobs have separate local authentication directories; credentials never become artifacts.

Provision each slot with a separate file-backed `codex login` outside repository checkouts.
Do not copy a rotating login between slots or continue using a seeded session elsewhere.
Validate two independent sessions concurrently, including refresh recovery, before expansion.
Keep capacity at one until deployment and provisioning are complete; then verify hosted
reviews at two slots before validating fifteen concurrent hosted reviews.
If persistence fails, stop admission and reseed the affected stream before resuming.

## Actual verification

On 2026-11-30, two new sessions for the same account had distinct refresh tokens.
Codex CLI 0.171.0 completed overlapping tool-free model calls with both sessions.
A second overlapping pair deliberately replaced only the local access-token cache
with an invalid probe value: both CLI processes recovered, rotated their independent
refresh tokens, updated the cache timestamp and returned `OK` with exit zero.
The refresh probes overlapped from Unix time 1796047201.410 through 1796047207.790.
No direct OAuth refresh endpoint calls were made and no tokens were logged.
The refreshed sessions were stored privately as protected environment secrets 02 and 03.
An older-cache timestamp alone did not trigger refresh in this client.
These local calls verify session isolation and CLI recovery, not the hosted review runtime.

The remaining independent logins, current-head CI and configured review, deployed
workflow, hosted persistence, and fifteen-way hosted acceptance remain pending.
The current GitHub credential lacks `read:project`; native planning synchronization is pending.
