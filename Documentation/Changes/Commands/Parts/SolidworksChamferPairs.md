# Edit the distances of a generated SOLIDWORKS edge chamfer

Use `SetChamferPair` to change a generated block with one distance chamfer between a single setback and two independent setbacks. The stock and selected edge stay fixed. Choose whether D1 stays on the current face or moves to the other face incident to that edge.

## SDK

Start with the [measured JSON export](SolidworksGeneratedPartSdk.md) of EqualDistanceEdge. The disclosed unequal part uses the opposite face, a second distance of 8.375 mm and its own locator. Supply its parsed measurement envelope in `envelope`, with the compression option passed separately.

```python
from io import BytesIO
from pathlib import PureWindowsPath

from convert import open_document, write_document
from convert.api.SetChamferPair import SetChamferPair

original = open_document("EqualDistanceEdge/Editable.json")
paired = SetChamferPair(original, 8.375, SwapFace=True)
single = SetChamferPair(paired, None, SwapFace=True)
locator = PureWindowsPath(original.metadata["solidworks.part_locator"])
output = BytesIO()
result = write_document(
    paired,
    output,
    destination_format="solidworks.sldprt",
    allow_carrier=False,
    values={
        "solidworks_classic_deflate": True,
        "solidworks_native_measurement": envelope,
        "final_destination": str(locator.with_name("UnequalDistanceEdge.SLDPRT")),
    },
)
```

Choose `SwapFace=False` to retain the first distance face. Set the second distance to `None` to return to a single setback. The operation must change the number of drivers. Both values must be finite, positive and smaller than their respective stock spans. Two distances must be distinct. To edit existing sizes without changing the mode, pass the current driver IDs from the returned feature to `EditPartSizes`. [The feature and driver IDs change](../../../Gotchas/Conversion/Solidworks/Dimensions/ChangingChamferOwners.md) when a driver is allocated or released.

The supported projection has one Front Plane rectangle, one forward blind boss and one distance chamfer with a single straight edge and a signed face selection. The SDK checks both models and preserves the original measurements and source identity for regeneration. A successful edit alone does not permit publication. The requested result must have a separate exact [measurement](../../../../re/solidworks/measurements/2026/ChamferDistancePairDisclosedNative01.json) for its full archive and locator.

## Evidence

On 2027-01-01 [revision 1ccd85dcf2db](https://github.com/TryUniCAD/Kit/commit/1ccd85dcf2db3cff79319100bb0e95b966a06a1b) used Windows 11, Python 3.13.0 and zlib 1.3.1 with explicit classic compression. Each input came from editable JSON without a native source archive. Kit serialized the changed model and generated the following outputs through public file conversion. Each archive and its fresh Kit JSON matched the [independently generated target](https://github.com/TryUniCAD/Kit/commit/2c0c2f49689e72f33b2f8fb947a290e37a013a92) byte for byte.

| Output | Distances in mm | D1 face | Bytes | SHA-256 |
| --- | --- | --- | ---: | --- |
| UnequalDistanceEdge | 4.875 and 8.375 | Maximum Y | 9,174 | `e4fdfc9bf94e51fa2d6f0e2fd69e533539ce85f71f1a6283b119648fc7e696bb` |
| EqualDistanceEdge | 4.875 | Maximum X | 8,990 | `3d550644a3c0730f3204794d923e7351a6d82c95782d4d6570ce55cf0d8ccded` |

The [candidate suite](../../../../tests/Convert/Solidworks/PlainWriting/ColdChamfer) covers both directions, separate size edits, source integrity, an opposite corner and a cap edge. Candidate execution is pending. No new SOLIDWORKS session ran. The [existing evidence](../../../../re/solidworks/records/ChamferWriter2026.md) covers two exact parts on one edge. The other sizes and edges, angle modes and general chamfer support remain unqualified.
