# Counted distance handles can select profile edges

The reader may publish a native line as a closed profile edge. Its marker is
then absent from the separate marker entity list. In the V8 block, the two
counted line slots for sketch 605 dimension D1 select closed profile edges
1 and 3. Their source spans start at 584680 and 584864 in the decompressed
resolved feature stream.

Look up both marker and profile lines by the offsets obtained from the counted
line array. Keep the saved operand order and check the perpendicular length.
Some dimensions store twice the geometric gap, which is not an ordinary
parallel line distance.

[Observed source offsets and limits](../../../../re/solidworks/records/ClosedProfileDistances.md)
