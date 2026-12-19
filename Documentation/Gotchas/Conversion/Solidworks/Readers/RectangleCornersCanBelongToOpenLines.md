# Rectangle corners can belong to open lines

Four axis-aligned corner coordinates can come from two separate parallel
lines. The geometric rectangle fallback used to emit four edges as well as
the two original lines in this case. If the saved line handles resolve to an
incomplete set of rectangle sides, preserve the individual lines.

The `dim-linked` registry captures provide two parallel lines with their
own endpoint handles. The stored linked driving dimension remains valid
when the synthetic rectangle is removed.

[Format evidence](../../../../../re/solidworks/records/OpenRectangleAndSplitPlaneOwnership.md)
