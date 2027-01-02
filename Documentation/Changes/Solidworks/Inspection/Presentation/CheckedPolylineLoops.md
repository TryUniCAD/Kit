# Project six-edge sketch loops with reciprocal adjacency

For candidate six-edge cycles, the part reader checks the counted line
and point tables, reads each line and requires two matching incident
handles at each vertex. The document exposes oriented lines in
`closed_profile_entity_ids`. Inspect `native_reversed` for the saved
direction and `endpoint_indices` for the source slots. Point lookup for
these vertices requires a declared axis and excludes the incident line
class. The class for repeated adjacency handles is inferred locally from
the reciprocal table, without claiming a complete archive map.

The [paired replay](../../../../../re/automation/Acceptance/PolylineProjection/Evidence.json)
checked 58 parts and 65 component links. Five loops restore 30 edges and
30 vertices, with nine reversed edges. The valve sketch regains its
6.5 mm horizontal binding. Two candidate loops with an edge outside the
line table remain unsupported. The missing turbo subassembly and native
qualification remain open.

The [final reader](../../../../../re/automation/Acceptance/PolylineProjection/Final.json)
kept all five loops. It withholds two-handle lengths from radial matching
while preserving the edge requirement for fallback rectangles. This removed
14 unsupported radii and four unsupported diameters in 12 parts. Four
estimated body bounds changed and remain unverified. The newly visible
operand tokens raise unresolved findings from 18,984 to 19,020.

The before and after comparisons against 428 retained saves agreed.
166 complete profiles matched native radii and centres. 245 saves lacked
a circle profile and 17 inch diameters remained unresolved. These are
retained comparisons without new independent qualification.

Use paired supervisor outputs from 43820a8d09 (BASE), c4c17995a7 (LOOP)
and 8dac317ebe (FINAL). Run from a checkout with the pinned part blobs
and supply unused report paths. For native comparisons use the verifier
and frozen baseline identified in the final evidence and run on clean
LOOP and FINAL reader checkouts separately.

```sh
python -B re/automation/Acceptance/PolylineProjection/Compare.py BASE LOOP LOOP_REPORT
python -B re/automation/Acceptance/PolylineProjection/CompareLinear.py LOOP FINAL LINEAR_REPORT
python -B re/automation/Acceptance/PolylineProjection/VerifyRadial.py --verifier VERIFIER --store EXPOSURE_DB --baseline FROZEN_ID --output NEW_REPORT
```
