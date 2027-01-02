# Four aligned points are not a rectangle

The byte scan takes four sketch points at the corners of an axis-aligned box as a rectangle. It then publishes four lines. Circle centres, pattern copies and chamfer ends can also sit at such corners, so the scan invents lines that the sketch does not hold.

In the measured saves this happened in `sk-rectangle-circles-independent`, `sk-circular-pattern` and `sk-chamfer`.

Use the decoded line table. Keep the rectangle only when saved lines join all four corner pairs.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedSketchShapes.md) for the evidence and limits.
