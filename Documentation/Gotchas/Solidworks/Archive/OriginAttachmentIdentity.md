# Dimension attachments can misreport the sketch origin

In the measured `sketch-point` saves, both dimensions run from the sketch origin to a point. The SOLIDWORKS dimension attachment list gives the origin the id `[0, 1]`, which is the id of the sketch point itself. The file and the SOLIDWORKS relation list both give `[1, 2]`.

Compare attachment ids with the relation list, not with the attachment list alone. The attachment positions are correct in both, so a position check does not show the conflict.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedHoleRecords.md) for the evidence and limits.
