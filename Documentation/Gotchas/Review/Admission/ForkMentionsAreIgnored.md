# Earlier dispatchers ignored fork mentions

A valid review mention can receive no reaction even when the webhook is healthy.
The original admission path required both PR repositories to match the configured repository ID.
It ignored fork heads before adding the eyes reaction.
The legacy dispatcher is disabled while webhook dispatch is enabled.

PR #449's mention `7375338869` came from an authorized user with the exact configured command.
Its head repository is `Stephen316/Kit` (1432602074), while the target is `TryUniCAD/Kit` (1319351679).
That mismatch explains its missing acknowledgement and account-review run.
A conflicting branch alone does not cause this admission rejection.

Deploy the [opening review workflow](../../../Changes/Review/Admission/OpeningReview.md) and update the signed Worker for fork mentions.
The base repository owns credentials and publication. The head repository ID and commit identify data only.
Do not treat the absence of a reaction as a completed review.

Sources: `tools/ReviewCloudflare/Worker/ReadPull.py`, `AdmitMention.py`, and `DispatchReview.py`.
[Observed mention](https://github.com/TryUniCAD/Kit/pull/449#issuecomment-7375338869).
