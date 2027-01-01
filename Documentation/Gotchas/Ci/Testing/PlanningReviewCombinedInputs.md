# Combined planning input size can exhaust the review context

The per-file limit for `Links.json` is 200,000 bytes. It is also part of a 900,000-byte context with policy pages, changed inputs on both revisions and generated verification receipts.

[The second SDK candidate](https://github.com/TryUniCAD/Kit/actions/runs/53166087987/job/164637771574) failed `CheckPlanReview[input]` with incomplete input after the open delivery inventory grew. The job did not identify an omitted field. `Links.json` alone was within its limit at 198,859 bytes. The JSON-encoded policy pages and planning snapshots already accounted for about 893,000 bytes before context metadata and proof. This estimate does not include unrelated source excerpts.

Serialize each scope link, schedule and extra task as one JSON record per line and check the full parsed value for equality. This reduced the source to 175,414 bytes without removing records, evidence or dependencies. Regenerate the planning views and require a new candidate. Retain the size limits, the two-source reconstruction case and all omission checks.

[The expanded assembly candidate](https://github.com/TryUniCAD/Kit/actions/runs/53193281035/job/164723807714) also reported incomplete coverage for the combined input. The planning links had reached 186,006 bytes. Use the same one-record-per-line convention for the tasks in `SdkScopes.json`. This brought the SDK input from 95,310 to 82,343 bytes. The entire parsed structure including the original task order compared equal. The combined check still needs to pass on the new candidate.
