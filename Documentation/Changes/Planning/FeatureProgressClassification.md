# Feature progress classification

The README progress generator counts a feature as Complete or Verified only when the project item's Feature progress field explicitly says so.
Blank fields remain Not completed even when the workflow status is Done or a legacy recorded status says complete or implemented.
Verified still requires a revision-pinned repository evidence link; a link alone does not establish CAD acceptance.
The [progress guide](../../Planning/ReadmeProgress.md) describes the field and the [workflow status gotcha](../../Gotchas/Planning/WorkflowStatusIsNotFeatureCompletion.md) explains the distinction.

The generator process fixtures exercise the workflow categories, explicit feature values, conflicting legacy markers, duplicate handling, and refusal of invalid verification evidence.
Six generator and publisher process scenarios passed locally with the locked development dependencies.
No live progress assets or project fields were changed by this repair.
