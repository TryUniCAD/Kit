# Editable straight slots in Kit JSON

Use `SlotDocument` to turn a [straight slot design](StraightSlotPreviews.md) into a Kit document. The document includes the Front Plane, one sketch, a blind extrusion and one solid. Set `IncludeBrep=False` to omit the boundary representation while retaining the drivers, sketch, feature history, mass properties and topology counts.

```python
from dataclasses import replace

from convert.api.PreviewSlot import StraightSlot
from convert.api.SlotDocument import EditSlot, ReadSlotDesign, SlotDocument
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.VectorPlane import PlaneVector

design = StraightSlot(PlaneVector(0, 0), 10, 40, "overall", 0, 6)
document = SlotDocument(design)
loaded = CadDocument.from_json(document.to_json())
original = ReadSlotDesign(loaded)
narrow = EditSlot(loaded, replace(original, Width=6))
restored = EditSlot(narrow, original)
```

The example keeps the 40 mm outside length. Narrowing the slot from 10 mm to 6 mm moves the second cap centre from 30 mm to 34 mm. To fix the axis instead, use `LengthMode="centers"` and supply the distance between cap centres as `Length`.

| Owner | Driver | Meaning |
| --- | --- | --- |
| Sketch | StartX, StartY | Fixed start centre in millimetres |
| Sketch | Width | Cap diameter in millimetres |
| Sketch | Length | Independent length in millimetres |
| Sketch | Heading | Angle from positive X in radians |
| Sketch | LengthMode | Explicit choice of centres or overall span |
| Boss | D1 | Forward blind depth in millimetres |

The document source identifies an authored Kit model. Its digest covers the ordered driver records. The construction midpoint is an authored aid. `ReadSlotDesign` regenerates the expected document and compares its complete canonical JSON before returning the design. `EditSlot` performs this check before replacing the design and retains the original projection. Stale values, extra fields, changed owners, inconsistent solids and unrelated documents are refused. To edit, pass a revised design through the API. Changing a parameter record in isolation leaves the rest of the graph stale.

## Evidence

Windows SDK 1536c7adf0d123a9c27c88735b2b19083cce804d exported and reopened 160 Kit JSON documents per runtime on Python 3.13.0 and 3.14.6. All 160 cross-runtime pairs and all 320 JSON re-encodings matched by SHA-256. All seven drivers, the volume, surface area and centroid matched the input designs and corresponding previews. All 20 restorations per runtime recovered the original bytes. No native session, saved slot interpretation, SLDPRT publication or catalogue qualification.

The five placements each used both length conventions and both projections. Each set contained the starting model, width, length, heading, origin and depth edits, restoration and a switch to the other length convention. The full exports each contained six faces. The design-only exports omitted the solid geometry. All measurements used the [disclosed preview inputs](StraightSlotPreviews.md#evidence).

The [shared integration cases](../../../../../../tests/Convert/Solidworks/SlotDocuments) exercise JSON round trips, integer and floating point drivers, edits, exact undo and refusal of conflicting geometry, ownership and metadata.

## Limits

Only documents generated from this straight slot definition are admitted. A matching outline alone cannot establish the slot manager, saved point semantics, dimension handles or native edit behaviour. The [saved slot reader](../../../Archive/Sketches/SavedSketchPatternRecords.md) remains separate. These exports do not qualify a SOLIDWORKS file or an independent holdout.
