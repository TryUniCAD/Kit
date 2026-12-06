# The review budget fixture edits the first extra planning task

The planning register accepts additional tasks at any position. The generated
review budget process fixture reads the first entry in the extra-task array
and appends text to its existing blocker. A new task inserted before the
original entry can fail that process check with a missing blocker.

Keep the existing first entry in place when adding a planning task. Regenerate
the planning views and verify the review budget process case.

[Observed GitHub job](https://github.com/TryUniCAD/Kit/actions/runs/47452416018/job/145457295462)
