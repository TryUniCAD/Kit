# Retain rename paths throughout context fitting

PR #409 now retains the authenticated source entry's previous filename as `previous_path`, alongside the proposed `path` and original status. Reviewers can identify the original pathname after redundant patch text is removed. Before and live-target snapshots still come from the original path; the proposed snapshot comes from the new path.

Identity metadata also survives explicit budget omissions, oversized-source refusals and verified generated-output compaction. Missing snapshots remain explicitly omitted and cannot become complete coverage. The forty-file, 160,000-byte snapshot, 900,000-byte context and bounded caller limits remain unchanged. No new caller-exhaustiveness claim is made.

The existing shared-suite context process cases now include actual Git renames across three independent commits. One case forces patch removal while retaining all snapshots; another forces omission of the renamed source; the third crosses the per-source size limit. The unchanged collector fails all three on missing `previous_path`; verification of the repaired source is recorded below.

Task `ReviewerPatchBudget`, branch `codex/review-complete-source-budget`, delivery PR #409. jdharcourt owns this bounded repair while historical ownership remains in the original entry. Dependencies are the existing collector, fitting pass and shared process suite. Status is active; current-head remote CI, configured review, native queue acceptance and project synchronization remain pending.
