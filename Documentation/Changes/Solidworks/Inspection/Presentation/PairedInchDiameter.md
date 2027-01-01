# Resolve paired display and driving inch diameters

The part reader checks an unresolved inch diameter when its sketch has
one dimension of that name and exactly two matching native scalars.
The first must be a display record, followed by a driving record with
the next object ID. Both operands must name the same indexed circle.
The driver must match the inch display precision and the unique circle
measured from its stored center and circumference point. The original
inch display, metric scalar and byte provenance remain inspectable.
Other duplicate-name cases keep their previous ambiguity guard.

## Verification

The [supervised replay](../../../../../re/automation/Acceptance/InchCircle/Evidence.json)
at 16e17bceb0 produced 58 matching part pairs. Only Piston Ring KF
changed. The two measured diameters were 86.106 and 78.74 mm. Its two
lengths remained unresolved. All 65 part links from five assemblies
matched their standalone documents. The missing turbo dependency stayed
held. Seven changed source records and seven negative synthetic feature
streams withheld the affected binding. A separate generated stream
recovered a 25.4 mm circle. The evidence is limited to this measured
layout. No independent live edit or complete conversion is claimed.
