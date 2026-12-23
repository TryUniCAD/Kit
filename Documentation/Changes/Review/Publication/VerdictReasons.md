# Read the reason for a review decision

The PR review and its check summary show the verdict and a short reason before the verification details.
An approval explains why the change qualifies and keeps any advisory suggestions visible.
A change request identifies the highest priority blocker.
The report keeps the assessment, grouped findings, source links and applicable diff conversations.
When a draft, conflict, missing input or scope mismatch prevents approval, the report identifies that condition.

An unscored report cannot approve code.
If the reviewer returned no valid assessment, the report gives a reason and a recovery step.
It omits the empty findings section.
An incomplete assessment or a low rating without a blocking finding also stays unscored in the public report.
The workflow retains the original valid assessment and any findings.
It records a null score for a missing assessment.
The model must still return an integer score.

Read the selected file count and excerpt limits to understand coverage.
Open the verification details to check the revision.
Use the workflow artifacts for execution and spending information.
This change preserves the admission limits, approval threshold, reviewer identity checks and mention receipts.
It does not deploy the protected workflow or change past reviews.

## Evidence

The [review of PR 600](https://github.com/TryUniCAD/Kit/pull/600#pullrequestreview-6487693715) gave revision `9dc17af587c915882d811988bd52c4b86008df4d` a score of 3/5.
[Run 51449427380](https://github.com/TryUniCAD/Kit/actions/runs/51449427380) recorded one failed turn, zero completed turns and zero reviewer messages.
The [published score came from the fallback](../../../Gotchas/Review/Publication/UnscoredReview.md).

The process cases exercise assessment, validation, native review publication and failure notices.
Remote results and protected deployment are separate evidence.
The [planning register](../../../Planning/Links.json) tracks `ReviewerVerdictReasons` under `ReviewerPresentation`.
