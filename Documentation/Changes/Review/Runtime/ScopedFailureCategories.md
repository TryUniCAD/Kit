# Scoped review failure categories

Adaptive review retains a fixed failure category when its runtime exits without a reliable verdict. The existing private stderr classifier supplies its predefined categories; guarded error event codes contribute only fixed counters and an unambiguous allowlisted category. Unknown or conflicting event codes remain unknown. No raw error text, stderr, event message, or model content is added to the retained diagnostics. A failed runtime remains failed and does not become an approval.

The existing scoped process compatibility path exercises recognized stderr, structured event codes, unknown malicious values, and secret exclusion without a paid model call. CI must run that POSIX process coverage on the published revision. Past discarded errors cannot be recovered; protected deployment of this change is separate from the PR.

Local Windows subprocess checks exercised recognized stderr and event codes, an unknown secret-bearing code, failed execution status, and secret exclusion. The existing scoped compatibility script reached an unrelated planning-input assertion on Windows and skips its POSIX transport cases there; hosted POSIX coverage remains required.

The CI follow-up splits event classification from counting, uses compliant local names, and places the [failure-category gotcha](../../../Gotchas/Review/Runtime/Diagnostics/ScopedFailureCategories.md) in a focused directory. Full-tree path policy, changed-source steering, and focused Mypy pass. Four fresh child-process event scenarios verify known categories, nested errors, non-string and secret-bearing unknown codes, and absence of the supplied secret marker from retained output. Hosted POSIX compatibility remains independently required.
