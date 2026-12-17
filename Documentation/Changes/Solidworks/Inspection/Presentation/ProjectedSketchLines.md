# Read planar projected sketch lines

The part reader checks edge backups automatically while reading sketches.
It separates the counted point and segment arrays, reads the ordered
handles after the edge label and compares both referenced points with
the planar backup coordinates. The supported layout requires the straight
backup declaration, matching point types and a unit interval. The
[sketch loader notes](../../../../../re/solidworks/records/Sketch.md)
describe the point table and segment handles.

Inspect `projected_handles` on a decoded line. The original edge record
is retained and `external_edge` remains unqualified. Matching endpoints
does not identify the upstream feature or establish an editable link.
Other layouts keep their existing interpretation.

## Verification

The [supervised replay](../../../../../re/automation/Acceptance/ProjectedEdges/Evidence.json)
at 232c1c7952 compared 58 paired parts with the previous reader. Five
documents changed. Both ends of 74 lines matched their backup coordinates
and 91 additional point records became typed geometry. All 65 linked
component documents matched 41 standalone parts. A missing turbo
subassembly still blocks one assembly. There are 21,088 unresolved part
findings and no native acceptance claim.

Run `python re/automation/Acceptance/ProjectedEdges/Challenge.py` in
a checkout with the recorded Git blob. Eleven cases exercise a real
sketch including single-edge corruption and preservation of unaffected
edges. Nine generated integration cases cover oblique endpoints,
table counts, backup types, duplicate labels and coordinate conflicts.
