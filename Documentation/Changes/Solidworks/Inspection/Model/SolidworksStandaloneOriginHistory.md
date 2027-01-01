# Standalone SOLIDWORKS rectangle history

For a part with one fully resolved standalone rectangle, inspect
`open_document(path).feature_timeline`. The system Origin now lists its
saved principal datum in `input_feature_ids`. The authored sketch lists its
own support datum followed by the Origin that supplies its coincident point.

The [P01 YZ capture](../../../../../re/automation/PairedCaptures/P01/solidworks-75b9308cf13e/measurements.json)
distinguishes the two planes. The Origin sits on Front Plane. The sketch
sits on Right Plane and uses the Origin as a point reference. The sketch's
`support_plane_id`, geometry, relations and dimensions stay intact.

## Evidence and limits

The [resolved profile reader](../../../../../re/solidworks/WriterResearch/ResolvedOrigin.md)
owns the system datum reference and the
[raw profile state](../../../../../re/solidworks/records/OriginProfileStateEvidence.md).
The Origin step retains both four-byte source spans. The state value remains
unclassified. The authored step carries the existing
[coincidence evidence](../../../Research/Readers/SolidWorksRectangularPlaneEvidence.md)
for the fixed external point.

Both links depend on the complete standalone feature roster, matching typed
records, an earlier datum and Origin, and one active origin coincidence.
An extra owner or a contradictory datum leaves the original timeline in
place. The reader keeps the existing partition diagnostics. No new writer
or general sketch support follows from these dependencies.

The [integration cases](../../../../../tests/Convert/Integration/Solidworks/RectangleHistory)
cover the six P01 saves in full and design-only reads, including separate
width and height edits, inch display and YZ placement. They also exercise
neutral JSON and damaged inputs. The earlier
[terminal Boss evidence](../Parts/SolidworksOriginSupportOwner.md)
has a separate boundary. Candidate execution and native acceptance remain open.
