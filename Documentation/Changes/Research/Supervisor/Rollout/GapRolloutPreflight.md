# Gap rollout preflight

The read-only `GapRolloutPreflight.py` checks a stopped supervisor and candidate deployment or rollback configuration.
It checks pins, process inventory, repair holds, ticket receipts, reservations, and cost report attribution.
The [operator reference](../../../../Reference/Research/Supervisor/GapRolloutPreflight.md) describes inputs, invocation, and limits.
A clear report is not deployment authorization or evidence of rollback recovery.

Verification used synthetic process-boundary cases with unchanged fixture inventories.
No live state, held-out inputs, CAD runtime, or paid calls were used.
