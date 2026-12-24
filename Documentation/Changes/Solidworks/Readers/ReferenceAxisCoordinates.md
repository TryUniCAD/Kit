# SOLIDWORKS reference axis coordinates

The native part reader exposes saved reference-axis endpoints as metre-valued
reference parameters. The timeline includes the ordered endpoint pair and,
for a pattern with a resolved datum direction, the source feature ID. For a
framed line direction the reader evaluates the two saved stations on the
line and records the source byte span for the resulting coordinates.

Endpoint parameters describe resolved geometry. Feature dimensions continue
to provide pattern spacing and instance count. Unresolved directions retain
their existing feature data. The reader does not launch SOLIDWORKS.

Offline verification compared the endpoint pairs directly with the
linear-pattern, circular-pattern and standalone reference-axis Registry
measurements. The differential against `f9b8e21a2167` covered 5,901 file
paths and 1,827 reader inputs after part-byte deduplication. The reader added
204 reference parameters across 31 inputs. Twelve inputs gained the exact
pattern axis as a feature input. All existing parameter values and the five
existing reader refusals agreed across the two revisions.

The [format evidence](../../../../re/solidworks/records/PatternAxisCoordinates.md)
records the saved fields and coverage limits. The
[qualification note](../../../Gotchas/Research/Readers/SolidWorks/SolidWorksAxisCoordinatesAreReferences.md)
explains how to compare the endpoint witness.
