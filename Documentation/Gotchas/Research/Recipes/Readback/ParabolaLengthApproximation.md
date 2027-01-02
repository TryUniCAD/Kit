# SOLIDWORKS approximates parabola lengths

`GetLength` on a sketch parabola can be off by more than 0.000001 mm. In `parabola-focus-3` it returns 27.139281425 mm. The exact length for the same focus, apex and ends is 27.139280293 mm. In `parabola`, with a focal length of 5 mm, the error is only 0.00000002 mm.

The capture also samples the native curve speed at 48 points. Integrating those samples gives 27.139280218 mm, which agrees with the exact length and not with `GetLength`.

Compare a decoded parabola with `GetLength` first. When they differ, use `MatchParabolaLength`, which recomputes the length from the saved samples.

See the [change record](../../../../Changes/Research/Capture/SolidWorks/SketchStructureChecks.md).
