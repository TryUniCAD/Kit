# Retry a displaced reader investigation

A configured offline reader can wake again after its result was invalidated
during settlement. The controller checks both the job and settled session,
requires a changed selection or ranking digest under the same reader revision
and uses the existing repeat allowance. The previous attempt stays in the
ledger. A new job identity keeps the next investigation separate.

The normal wake command needs no new settings. Settings-only changes,
interruptions without a verified result, unchanged snapshots and ordinary
evidence holds stay held. This path grants no capture or model permission.

A Windows process smoke changed the selection at the result checkpoint.
The controller advertised a retry and finished the next reader attempt.
Changing only the timeout kept the original held. Four consecutive changes
stopped after three retries with distinct attempt identities. The fixture
used the offline worker and a private subset of a P03 ranking.

See [why an invalidated job can survive a refresh](../../../../Gotchas/Research/Working/Rules/DisplacedReaderAttempt.md).
