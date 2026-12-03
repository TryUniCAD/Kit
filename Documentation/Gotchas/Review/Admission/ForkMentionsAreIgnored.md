# Fork review mentions receive no acknowledgement

A valid review mention can receive no reaction even when the webhook is healthy.
The deployed admission path requires both PR repositories to match the configured repository ID.
It returns an ignored response for fork heads before adding the eyes reaction.
The legacy dispatcher is disabled while webhook dispatch is enabled.

PR #449's mention `7375338869` came from an authorized user with the exact configured command.
Its head repository is `Stephen316/Kit` (1432602074), while the target is `TryUniCAD/Kit` (1319351679).
That mismatch explains its missing acknowledgement and account-review run.
A conflicting branch alone does not cause this admission rejection.

Keep the same-repository restriction until a separately reviewed fork trust boundary is implemented.
Do not treat the absence of a reaction as a completed review.

Sources: `tools/ReviewCloudflare/Worker/ReadPull.py`, `AdmitMention.py`, and `DispatchReview.py`.
[Observed mention](https://github.com/TryUniCAD/Kit/pull/449#issuecomment-7375338869).
