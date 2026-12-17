# Localized projected sketch lines

Run the pinned SOLIDWORKS reader to inspect projected lines labeled
`Arista` in the source. The reader locates the endpoint table after the
serialized label. It verifies the counted point and segment arrays,
straight backup type, unit interval, and both ordered point coordinates.
Inspect `projected_handles` and the resulting planar line in the neutral
document.

A label and two slots are insufficient. The reader preserves the native
record when the backup type or point coordinates do not corroborate a
straight line. Projected lines retain the original record and their
upstream association remains unresolved.

The [source evidence](../../../../../re/solidworks/records/LocalizedProjectedLines.md)
records the stream offsets. The 58-part pinned replay recovered 27
projected lines across four parts. The
[localized archive challenge](../../../../../re/automation/Acceptance/ProjectedEdges/LocaleChallenge.py)
verified the original and rejected eight altered witnesses. Native
rebuild and edit propagation remain unverified.
