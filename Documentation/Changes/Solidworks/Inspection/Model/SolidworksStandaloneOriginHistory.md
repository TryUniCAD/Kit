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
has a separate boundary. The offline result follows below. Native acceptance remains open.

## Accepted offline delivery

[Scoped approval](https://github.com/TryUniCAD/Kit/pull/983#pullrequestreview-6585305124) covered excerpts at `db9c41d621e6fabb7cb79e0e378d6bf824d2ac46`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53181190650) passed at `a9d3e87b6c504fb1cee9b1967d1f78c5fef14843`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/a9d3e87b6c504fb1cee9b1967d1f78c5fef14843) is `a9d3e87b6c504fb1cee9b1967d1f78c5fef14843`.

Offline rectangle origin history only. All 26 selected Linux cases passed, covering six existing P01 captures and conflicting history references in both geometry modes. No fresh native acceptance or feature qualification.

Linux call records for this scope (26 passed) · [TestReport-1](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18419255127) · [TestReport-4](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18419070624) · [TestReport-5](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18417939909) · [TestReport-6](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18418114604) · [TestReport-7](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18418597528) · [TestReport-13](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18417947520) · [TestReport-14](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18418337200) · [TestReport-15](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18418172678) · [TestReport-16](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18418436412) · [TestReport-24](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18418507871) · [TestReport-28](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18418224202) · [TestReport-29](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18417528416) · [TestReport-30](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18417328653) · [TestReport-32](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18418901169) · [TestReport-33](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18417828622) · [TestReport-36](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18418087962) · [TestReport-38](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18418199336) · [TestReport-39](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18418323480) · [TestReport-42](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18418770933) · [TestReport-45](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18418616409) · [TestReport-46](https://github.com/TryUniCAD/Kit/actions/runs/53181190650/artifacts/18418691989)
