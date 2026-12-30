# A saved reviewer login can still be unusable

The model and credential persistence steps can both succeed when the client cannot sign in.
The host finishes the unscored report and saves the login file even after the underlying attempt failed.
For example, the usage receipts for [slot 08](https://github.com/TryUniCAD/Kit/actions/runs/51465671377) and [slot 09](https://github.com/TryUniCAD/Kit/actions/runs/51468091511) recorded authentication failures.
The [published review](https://github.com/TryUniCAD/Kit/pull/759#pullrequestreview-6489057060) correctly withheld approval.

Before enabling a numbered slot, confirm an independent successful sign-in and model response.
For hosted verification, check `assessment_available` in the coverage diagnostics and `completion_reason` in the same run's usage receipt.
A reported authentication failure requires restoring access. Incomplete counters alone do not identify the cause.
Keep the [single-slot recovery path](../../../../Changes/Review/Runtime/TenReviewSlots.md) available during rollout.
