# Check verifier observations before blind rule submission

The independent verifier records each save's source hash, bundle hash and member, and measurement file pin.
It records the field values from the independent native reopen alongside the verifier's projection.
The [completion check](BlindAdmissionHistory.md) requires a sealed report and current exposure history.

The [owner preflight](../../../../../re/automation/InferenceGrid/Authoring/Independent/PreflightBlindRule.py)
checks an existing blind evaluation against a pinned verifier report.
It reopens the pinned measurement bytes, checks the complete save roster, and compares each field.
It also checks the source and measurement bytes named by each evaluation row.
The [submission guide](BlindRuleSubmission.md#check-a-verifier-backed-evaluation) shows how to use it.

The preflight requires exact field names and units.
The owner supplies the blind custody assertion and binds the candidate evaluation to the frozen rule.
The preflight checks consistency with the supplied report at its pinned revision.
The existing submission command still controls chain and roster admission.

## Verification

Windows Python 3.14 process smoke used two synthetic cases with three saves each and stubbed worker projections.
The preflight returned readiness for six exact rows and held 11 invalid inputs.
Those inputs covered missing pins, dropped rows, changed bytes, and disclosed evidence.
Native acceptance and original-part retries remain open.
