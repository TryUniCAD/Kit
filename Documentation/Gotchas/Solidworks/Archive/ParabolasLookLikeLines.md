# Parabolas look like lines

A parabola record starts like a line record: it holds two end point slots at the same place. The scan published it as a native `line`.

The `sgParabola` record then holds the focus, apex and shoulder slots, and an eccentricity of exactly 1.0 at byte 96 of the marker. Use that value only to decide that the tables must be read. The decoded `parabolas` table decides the kind.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedSketchShapes.md) for the evidence and limits.
