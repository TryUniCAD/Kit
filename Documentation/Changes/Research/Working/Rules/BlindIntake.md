# Submit pinned evidence during an intake wake

Set `intake.reader.reviewed_rules` to an existing absolute chain
`Knowledge` directory. Add `intake.blind_submissions` to the trusted
gap configuration together with `intake.blind_exposure_store`, the absolute
path to the verifier's existing SQLite database. Refresh the supervisor pin.
See [completion and ownership checks](BlindAdmissionHistory.md). Supply an ordered list
of 1 to 64 owner-approved objects. Each contains the absolute paths
`record`, `report`, `evaluations`, the lowercase digests
`record_sha256`, `report_sha256` and the verifier `slot`. Use one row
per record digest. Keep evidence paths and receipts private.

The next wake processes at most one new row after controller recovery
and before reading parts. It checks both checkouts and the intended
reader, then runs the [verifier preflight](BlindVerifierBridge.md) and
[blind chain](BlindRuleSubmission.md). A changed roster goes through
normal intake. Unattempted rows wake the next periodic intake check.
Without this option the wake skips submission.

## Recovery

The chain's `BlindSubmissions` directory holds one JSON receipt per
request. The filename hashes the sorted JSON row extended with the configured exposure store path under `exposure_store`. A failed preflight
leaves other rows eligible. Correcting a path or a pin creates a new
request. Before calling the chain the owner exclusively creates a
second file named after the record digest with suffix `.claim`.
It names the first receipt and prevents automatic resubmission of that
record even through a different path. Preserve both files.

The intake timeout and stop marker also apply to the child. An interrupted
receipt or claim requires inspection of the gate and knowledge history
before owner recovery. A stop cannot undo a committed gate operation.
An existing receipt never proves admission. Only a current reviewed
roster can enable field application.

This consumes existing evidence. The owner remains responsible for
blind custody and the mapping from the frozen rule to the evaluated
implementation. It schedules no native work and grants no repair credit.

## Verification

A private Windows controller at 99b7f5e4bc respected a stop marker,
skipped an earlier claim, held two missing records on successive wakes
and retained the unchanged receipts on the following wake. Normal P03
training intake continued. A separate disposable process stopped within
one second when the marker appeared. These checks cover refusal and
progression. They do not prove unseen validation or CAD acceptance.
