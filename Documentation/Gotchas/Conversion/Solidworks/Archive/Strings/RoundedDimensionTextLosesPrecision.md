# Rounded dimension text loses precision

The SOLIDWORKS keyword stream can show a rectangle width as 158.16 mm while
the active sketch distance contains 158.1625 mm. Exact keyword matching
cannot bind these values. Using the displayed number preserves its
appearance but changes the recorded driving dimension.

Prefer the exact typed distance when its name, owner and ordered point
handles identify the same dimension and the scalar agrees with the
saved perimeter edge. Keep the rounded string as source text.

[Typed length recovery](../../../../../Changes/Solidworks/Inspection/Model/SolidworksRectangleScalarPrecision.md)
