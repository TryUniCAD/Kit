# Preserve the saved standalone SOLIDWORKS circle diameter

The strict and default readers now recover the full saved diameter when the
compatibility projection is based on a rounded keyword annotation. The
standalone history parser must first establish the unique circular member and
its driving dimension. The keyword number must match the fallback parameter
and corroborate the typed scalar to its printed decimal precision.

If the rounded annotation prevented the compatibility reader from assembling
the profile, the typed reader can recover the same circle from the unique
geometry marker inside the owned arc span. It checks the marker identity,
centre and radius and binds the diameter to the actual profile. The public
result retains the original display text and the provenance of the exact
driving scalar. The normal native part decode command exercises this path.

The Run35 edited capture reads 167.07999 mm in place of its 167.08 mm display
text. A separate Run32 baseline reads 138.57450000000003 mm in place of 138.57
mm. Both agree with independently retained licensed application reopen
observations for the driving diameter and circle radius. The Run35 regression
also tests an altered keyword value that contradicts rounding.

A deterministic Run35 catalogue decode replay reduced unresolved findings from
56 to 53 and retained the property diagnostic. The retained capture controls
used read-only control evidence. Full native qualification still requires fresh
controls and the remaining semantic evidence.

- [Record layout and source evidence](../../../../../../re/solidworks/records/CircularSketchOnly.md)
- [Standalone circle reader](../StandaloneCircleSketch.md)
- [Rounded keyword gotcha](../../../../../Gotchas/Research/Readers/SolidWorks/RoundedCircleKeyword.md)
