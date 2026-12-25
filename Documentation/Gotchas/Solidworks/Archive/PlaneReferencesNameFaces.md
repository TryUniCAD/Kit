# Offset plane references can name a plane or a face

`moFaceRefPlnData_c` stores its source in one wrapper. An offset plane built from a plane holds `moCompRefPlane_c` there. The support of a sketch on a solid face holds `moCompFace_c`.

Do not replace the plane check with a face check. A face-only rule reads holes correctly but stops 46 of the 797 retained saves earlier than before, including the `plane-offset` saves. Accept either class and refuse everything else.

The typed walk can therefore finish on a face-based plane. That does not mean that the plane is a datum offset, so check the wrapper class before treating it as one.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedHoleRecords.md) for the evidence and limits.
