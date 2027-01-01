# Change a generated SOLIDWORKS boss depth constraint

Use `SetDepthLink` to change the dependency between a sized rectangle and its boss without editing JSON fields by hand. It returns a new Kit document. The original source digest, locator, epoch and original driving sizes stay on the edited model until successful reconstruction.

## SDK

Start with the [measured JSON export](SolidworksGeneratedPartSdk.md) of an anchored Front Plane rectangle with independent depth.

```python
from io import BytesIO

from convert import open_document, write_document
from convert.api.EditPartSizes import EditPartSizes
from convert.api.SetDepthLink import SetDepthLink

model = open_document("DrivingDepth/Editable.json")
linked = SetDepthLink(model, True)
width_id = linked.sketches[0].parameter_ids[0]
wider = EditPartSizes(linked, {width_id: 47.875})
independent = SetDepthLink(wider, False)
output = BytesIO()
result = write_document(
    linked,
    output,
    destination_format="solidworks.sldprt",
    allow_carrier=False,
    values={
        "solidworks_classic_deflate": True,
        "solidworks_native_measurement": envelope,
        "final_destination": linked.metadata["solidworks.part_locator"],
    },
)
```

Linking updates the depth and extrusion length to half the current width. While linked, edit width through `EditPartSizes`. Releasing the link keeps the current depth as a driving dimension. In the example the independent depth is 23.9375 mm. Only the original linked model is sent for publication. The larger example needs a separate measurement before native output.

The switch must be boolean and change the current state. The API supports the [existing rectangular profile and exact expression](../../../../re/solidworks/records/SizedRectangleWriter2026.md) only. It refuses unrelated projections, mismatched lengths and unsupported equations. No expression text supplied by a caller is executed. Both the SDK and the CLI can restore a serialized edit using the usual measurement and destination restrictions.

## Evidence

On 2027-01-01 [revision deeef0a1bbe2](https://github.com/TryUniCAD/Kit/commit/deeef0a1bbe2702cec00132abef73890cd2bc8f5) exported both directions on Windows 11 with Python 3.13.0 and explicit classic compression. Each source consisted of editable JSON and the existing [measurement envelope contents](../../../../re/solidworks/measurements/2026/SdkWidthDepthPreparationNative01.json). There were no SLDPRT inputs. Each native file matched its separate measured target. Kit then read each archive and produced the exact [opposite projection](https://github.com/TryUniCAD/Kit/commit/2c0c2f49689e72f33b2f8fb947a290e37a013a92) byte for byte.

| Output | Depth role | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| Link | Derived from width | 9,157 | `5783b3944d76563ae8143b8789a923f1b07fb4eb94f4b59fef50b6b80ac696b6` |
| Release | Driving | 8,715 | `e1f2f33d2d4ab0d7c9b78096d1ece145a0d015444c2ad99fbac451ad56dbde56` |

Both outputs use a 39.125 by 17.375 mm profile and 19.5625 mm depth. See the [ownership pitfall](../../../Gotchas/Conversion/Solidworks/SameSizeDifferentDepthOwners.md). The [candidate suite](../../../../tests/Convert/Solidworks/PlainWriting/ColdEquation) checks both directions, numeric edits, stale state, different evidence and forged provenance. No new SOLIDWORKS session ran. No other profile, equation, size or native lifecycle is qualified by this offline change.
