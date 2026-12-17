# Resolve planar sketch points from their counted member table

The part reader uses the sketch archive cursor to consume each supported
point starting ten bytes before its marker. It checks the table boundary,
unique member identity, relation count, explicit planar coordinates and
member end. A point has a zero-based `point_slot`, its own `local_id`
and a 142-byte source span. Unsupported proxies and handle layouts retain
the prior interpretation. A point alone does not establish a curve or a
complete constraint. See the [loader notes](../../../../../re/solidworks/records/Sketch.md).

## Verification

Run the following commands at a clean reader root with pinned research
objects and the independent evidence checkout.

```sh
python -B re/automation/Acceptance/CountedPoints/Challenge.py
python -B re/automation/Acceptance/CountedPoints/VerifyPoints.py --verifier VERIFIER_ROOT --store EXPOSURE_SQLITE --baseline BASELINE --output NEW_REPORT
```

[Reader cb2af8c5f5](../../../../../re/automation/Acceptance/CountedPoints/Evidence.json)
matched the recorded native circle centres on 85 hole and 343 up-to
extrusion saves. These verify the centre layout on retained cases.
The general point layout was checked separately against the source
bytes, eleven source challenges and ten generated integration cases.

All 58 part pairs agreed. In 57 changed documents, 749 native geometry
records became points, 15 additional points surfaced and 2,039 existing
points preserved their geometry. Every reported point slot was checked
against the source identity and both coordinates. The unresolved count
fell from 20,486 to 18,988. All 65 component links matched. The missing
turbo source remains held. No fresh native qualification is claimed.
