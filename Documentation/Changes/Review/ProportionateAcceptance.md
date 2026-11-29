# Apply proportionate review acceptance

The reviewer applies a materiality threshold to findings, scope and necessary context.
Blocking findings must identify affected behavior, a supported trigger and practical impact.
Speculative concerns and minor historical, wording or checklist discrepancies remain advisory.
Small supporting documentation and verification edits fit the bounded delivery.

Optional context, exhaustive caller enumeration and proof of every edge case are not approval prerequisites.
A missing material contract, omitted changed source or mandatory acceptance evidence still blocks approval.
Exact generated reconstruction requirements remain in force.
The minimum score remains four. Revision, draft, conflict, deadline and security checks remain enforced.
Code approval no longer waits for CI; all applicable CI and native queue gates still apply before merge.
A fully assessed change without actionable findings normally scores five; advisory-only findings normally score four.

The prompt takes effect only after merge to the protected default branch.
Formatting and remote CI verify repository integration; live model calibration remains a separate post-merge observation.
This change does not repair source-budget omissions addressed in separate PRs.
