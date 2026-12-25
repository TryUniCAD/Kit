# Sketch ids repeat across entity kinds

A native sketch id such as `[0, 1]` is unique only within one entity kind. In `sk-rectangle-circles-lines` a circle and a line both have the id `[0, 1]`.

A relation names its operands by id and `segment_type`, where 0 is a line and 1 is an arc or a circle. Use both to find the measured entity.

See the [change record](../../../../Changes/Research/Capture/SolidWorks/SketchStructureChecks.md).
