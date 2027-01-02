# Inspect named SOLIDWORKS drawing segments

Read the cached model segments of the supported 2026 part views. Inspect their names and coordinates without loading the external models.

```python
from pathlib import Path
from convert.adapters.solidworks.SheetInventory.Edges.InspectEdges import InspectEdges, ProjectEdges

payload = Path("drawing.SLDDRW").read_bytes()
result = InspectEdges(payload)
for item in result.Views:
    print(item.Owner.SheetName, item.Block.NameValue, len(item.Block.Edges))

if len(result.Views) == 1:
    projection = ProjectEdges(payload)
    for model, sheet in zip(projection.Model.Edges, projection.Segments, strict=True):
        print(model.Offset, sheet.Start, sheet.End)
```

`Inventory` retains the [sheet inventory](SolidworksSheetInventory.md). The entries in `Views` follow the uncompressed `Contents/VBLists` stream. Each `Owner` identifies the saved sheet and referenced view. Its `Block` includes the exact numbered `ModelName`, `NameValue`, count and name offsets and the ordered `Edges`. Each edge carries the byte offset of its first coordinate and two spatial endpoints in metres.

`ProjectEdges` additionally requires a [single saved frame](SolidworksDrawingFrames.md) in `View`. It returns the original `Model` block and matching planar `Segments` in sheet metres. Each endpoint must be inside the model box to within one nanometre. An end-on segment can project to one point. Projection preserves the segment and its direction in the model data.

## Supported inputs

The [published record layout](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/Documentation/Gotchas/Conversion/Drawing/SolidworksDrawingEdgeRecords.md) uses printable UTF-16LE labels such as `poly5a-1@Drawing View1`. Require the numbered model stem to agree with the saved part reference, allowing ASCII case variation. The entire view name must identify exactly one view. The [numbered label and complete block](../../../../../Documentation/Gotchas/Conversion/Solidworks/Readers/Drawings/NumberedEdgeBlocks.md) determine the join. Sheet order, anonymous display order and matching screen coordinates cannot assign model segments.

Only [complete counted labels](../../../../Gotchas/Conversion/Solidworks/Readers/Drawings/CountedViewLabels.md) with a short wide-string header, printable ASCII text and a following zero unit are supported. The name offset points to the first character. The vertex search ends before the header. Extended lengths and other encodings are unqualified.

Each supported section has a single four-byte aligned count from 2 through 5,000. The first pair begins 20 bytes later. Records repeat every 204 bytes. Each pair consists of six finite doubles with magnitude less than a metre and a model span of at least one nanometre. These limits define the admitted profile. Missing, ambiguous, incomplete and inconsistent inputs raise `ValueError`. A drawing can support sheet inspection even when no edge block qualifies.

The observations establish no persistent [model topology identity](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/DrawingEdgeCorrespondence2026.md), occlusion, hidden-line state, drawing regeneration or conversion. Multiple views can return model edges. Mapping those edges into sheet coordinates remains open until display ownership is established independently.

The [sheet inventory](../../../../../src/convert/adapters/solidworks/SheetInventory/ViewOwners.py) rejects repeated view names across sheets, including case variants. The edge join also checks for an existing owner before inserting a name into its lookup table. A single block cannot disambiguate two owners.

## Evidence

Windows SDK `268c525c66c1e7a309dce5d4b46b39d9a3e95f78` reproduced all 30 edge and projection documents from `5900cab166b0b4589516d9eed3541ad6735696ff` with identical bytes. Both sets of 12 inventory outcomes and label observations matched. Two-sheet regression cases for exact and case-only duplicates are pending candidate execution.

Pinned comparison at 5900cab166b0b4589516d9eed3541ad6735696ff on Windows Python 3.13.0 and 3.14.6 matches 246ab24072c1cedb9a43ae92811e6af51bee0bfb on 12 inventory outcomes, 18 counted labels, 125 stored segments, 36 projected segments and two refusals per runtime. Reject partial UTF-16 names and exclude the header from coordinate data. Native acceptance remains open.

Windows SDK 089cc2affb6c8760a9f8c1b5e52e400fec070c79 read 125 stored model segments in 18 views on 10 of 12 original #108 drawings. The large and minimal controls were refused. All nine published counts and first points matched exactly. Five sole views projected 36 segments with endpoint differences below 1.4e-17 m against a separate calculation using #1038 frames. Python 3.13.0 and 3.14.6 exports agreed. Shared candidate execution is pending. No new SOLIDWORKS session, publication or native qualification.

| Drawing | Segments by view in stream order | Sheet projection |
| --- | --- | --- |
| standard | 5, 7, 7, 12 | Unassigned |
| angled | 5, 7, 10 | Unassigned |
| projected, multisheet, coincident | 5, 7 each | Unassigned |
| orient-front, scale3 | 5 each | 5 each |
| orient-top, orient-right | 7 each | 7 each |
| orient-iso | 12 | 12 |
| large, minimal | Incomplete | Unavailable |

See the [3.13 observations](../../../../../re/solidworks/SheetInventory/WindowsDrawingEdgesClassic.json), [3.14 observations](../../../../../re/solidworks/SheetInventory/WindowsDrawingEdgesModern.json), [comparison procedure](../../../../../re/solidworks/SheetInventory/README.md#named-segments) and [integration cases](../../../../../tests/Convert/Solidworks/Drawing/Edges/EdgeBlockTests.py).
