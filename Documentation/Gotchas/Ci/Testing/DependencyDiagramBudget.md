# Keep the review budget diagram above the source limit

The budget case expects a reconstruction receipt for the dependency diagram.
After shortening the copied task exits, the diagram measured 75,594 bytes.
The reviewer could include it directly, so the [receipt assertion failed](https://github.com/TryUniCAD/Kit/actions/runs/53288061049/job/165025990704).

In the budget fixture only, append ampersands to the copied exit text.
The planner escapes each one as `&amp;` in the SVG title. The resulting diagram
measured 175,594 bytes against the 160,000-byte source limit. The copied
links file remained 170,001 bytes against its 200,000-byte limit.

Keep both thresholds and the before and after receipt checks intact.
The live planning register needs no padding.
