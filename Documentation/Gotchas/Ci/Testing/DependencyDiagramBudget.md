# Keep the review budget diagram above the source limit

The budget case expects a reconstruction receipt for the dependency diagram.
After shortening the copied task exits, the diagram measured 75,594 bytes.
The reviewer could include it directly, so the [receipt assertion failed](https://github.com/TryUniCAD/Kit/actions/runs/53288061049/job/165025990704).

Padding only the diagram left the task index at 120,312 bytes, so the
[task receipt was still missing](https://github.com/TryUniCAD/Kit/actions/runs/53290177068/job/165032649083).

In the budget fixture only, append ampersands and vertical bars to the copied
exit text. The planner escapes ampersands in SVG titles and vertical bars in
Markdown tables. The generated diagram measured 177,594 bytes and the task
index measured 169,312 bytes. Both exceed the 160,000-byte source limit.
The copied links blob measured 187,004 bytes against its 200,000-byte limit.

Keep both thresholds and the before and after receipt checks intact.
The live planning register needs no padding.
