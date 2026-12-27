# Check private direction evidence before submission

This opt-in path depends on the [settlement exporter](https://github.com/TryUniCAD/Kit/pull/856)
and [capture handoff](DirectionCaptureEvidence.md) together in the trusted
research checkout. Missing components hold the submission. The owner must
control the ledger and approve the private run and its history independently.

Use the existing PreflightBlindRule command or owner inbox. Set the slot to
`principal-boss-direction-4`. Supply a separately pinned owner attestation
as the report. It requires the following JSON fields.

| Field | Value |
| --- | --- |
| `kind` | `private-direction-attestation-v1` |
| `validation_evidence`, `private_until_settlement` | `blind`, true, only when independently established by the owner |
| `record_sha256` | Exact candidate knowledge digest |
| `owner_request`, `owner_request_sha256` | Absolute private comparison request path and SHA-256 |
| `comparison_sha256`, `rows_sha256` | Independently retained comparison and unadmitted export digests |

Keep the original unadmitted export. The owner's separate validation evaluation
must match that export exactly except for the approved blind evidence level.
Include it alongside training, negative and regression evidence. Keep these
files in the private owner workspace. A synthetic exercise cannot authorize
an attestation. Do not copy observation rows into supervisor logs.

The checker verifies both depths on each of six signed axes, all twelve
archive and measurement pairs, the unchanged reader, the frozen implementation,
the complete inventory and exact settlement ownership. It never reruns
prediction. Scalar preflight remains unchanged. Success permits submission to
the existing evidence gate only. Source conditions, family history, bindings,
eligibility and original-part replay remain separate requirements.

A private Windows smoke combined the exporter and handoff in a temporary
checkout. Simulated native phases and an inert observer exercised twelve rows
through the CLI. Disclosure, changed direction, a dropped row, a stop marker
and missing settlement each held. No actual blind data, admission, CAD
execution or original-part repair was established.

For submission, keep the same exposure database available to the [verdict publisher](DirectionVerdictReservation.md). Both new and cached evaluations must pass the owner settlement checks.
