# The review budget fixture edits the first extra planning task

The planning register accepts tasks without a blocker. The review budget
fixture used to append text to the first task's existing `Blocker` field.
Inserting a task or resolving its blocker could stop the fixture before it
ran the reviewer.

The fixture now uses an empty string when the copied task has no blocker.
Keep resolved blockers out of the live register. The budget and oversized
input cases still exercise the same reviewer limits.

[Initial failure](https://github.com/TryUniCAD/Kit/actions/runs/47452416018/job/145457295462) · [Failure after project access was restored](https://github.com/TryUniCAD/Kit/actions/runs/52382349715/job/162026030632)
