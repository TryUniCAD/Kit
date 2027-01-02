# Editable standalone slot sketches

Use `SketchSlot` to make a Front Plane sketch in a Kit document. The document has a reference feature, one construction path, one closed four-curve boundary and no body. Each sketch owns its independent dimensions. Use [straight slot documents](StraightSlotDocuments.md) when a blind straight-slot extrusion is needed.

```python
from dataclasses import replace
from math import pi

from convert.api.SketchSlot import (
    CenterArcSlot, EditSketchSlot, LineSlot, ReadSketchSlot, SketchSlot, ThreePointSlot
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.VectorPlane import PlaneVector

origin = PlaneVector(0, 0)
straight = SketchSlot(LineSlot(origin, "start", 10, 30, "centers", 0))
centered = SketchSlot(LineSlot(origin, "center", 10, 30, "centers", 0))
arc = SketchSlot(CenterArcSlot(origin, 20, 0, pi / 2, 6))
upper = SketchSlot(ThreePointSlot(
    PlaneVector(-20, 0), PlaneVector(0, 20), PlaneVector(20, 0), 6
))
saved = CadDocument.from_json(upper.to_json())
original = ReadSketchSlot(saved)
wide = EditSketchSlot(saved, replace(original, Width=8))
restored = EditSketchSlot(wide, original)
```

All lengths are in millimetres. Angles are in radians, positive counterclockwise. Use a heading or starting angle between −π and π. The original points, mode strings and signed travel remain in the parameters after saving.

| Construction | Independent controls | Effect of an edit |
| --- | --- | --- |
| Straight | Anchor, start mode, width, length, length mode, heading | The starting cap centre stays fixed. |
| Centre-point straight | Anchor, center mode, width, length, length mode, heading | The midpoint stays fixed. |
| Centre-point arc | Centre, radius, start angle, signed sweep, width | A negative sweep travels clockwise. |
| Three-point arc | Start, through, finish, width | The middle point selects the side and the long or short path. |

Use `"centers"` to hold cap spacing as width changes or `"overall"` to hold the outside length. Edits can change the length convention. To switch anchor or arc construction, create a new sketch. Readback regenerates the entire graph and checks it against the saved document before accepting edits. A changed curve, driver, measure, feature or unrecognized payload prevents replacement.

The sketch attributes `slot.kind`, `slot.area_mm2` and `slot.perimeter_mm` describe the authored section. Kit follows the connected boundary, integrates its straight and circular portions and checks the result against the construction length and width. A clockwise path reverses [which end owns each cap](../../../../../Gotchas/Conversion/Solidworks/Readers/Sketch/ClockwiseSlotCaps.md). Arc slots require positive inner radius, a nonzero sweep shorter than a full turn and clear end caps. Coincident or nearly collinear defining points, unresolved joins, and numerically unstable profiles are rejected.

## Evidence

After [public type validation](../../../../../Gotchas/Ci/Analysis/SlotDesignExports.md) at `7b7a63ad6ef9d80d56c4d30236110d1392f7df75`, both Windows runtimes reproduced all 72 documents below byte for byte. The original measurements and edited dimensions were unchanged.

Windows exports at [`b5c4659a470c6855d365e37559a99ef70c2687c1`](https://github.com/TryUniCAD/Kit/commit/b5c4659a470c6855d365e37559a99ef70c2687c1) used Python 3.13.0 and 3.14.6. Each runtime produced six originals, 24 edits and six restorations. All 36 pairs had identical bytes. Each of the 72 documents reopened with the same JSON and drivers. Each restoration reproduced its original. The files contained one reference feature, one construction entity and a four-curve loop with no body.

The four [published recipes](https://github.com/TryUniCAD/Kit/blob/d22adeeec57ec18f1a5dedcb835ddf8b8b4b5e35/re/automation/CaptureTools/Catalogue/Recipes/SketchGeometry.py#L141-L171) supplied the baseline dimensions.

| Sketch | Path length in mm | Area in mm² | Perimeter in mm |
| --- | ---: | ---: | ---: |
| Straight | 30 | 378.539816 | 91.415927 |
| Centre-point straight | 30 | 378.539816 | 91.415927 |
| Three-point upper half circle | 20π | 405.265452 | 144.513262 |
| Centre-point quarter circle | 10π | 216.769893 | 81.681409 |

Additional designs covered a major three-point path and a translated short arc. For independent measurements, the three-point path length used the angle subtended at the through point and the chord length. For width W and path length L the section area is WL + πW²/4 and the perimeter is 2L + πW. Across the exports absolute errors stayed below 2.28 × 10⁻¹³ mm² and 2.85 × 10⁻¹⁴ mm.

The [integration cases](../../../../../../tests/Convert/Solidworks/SlotSketches) cover geometry, edits, reversals, refusals and stale data in the shared suite. Candidate execution is pending. This delivery concerns Kit-authored JSON. Saved SOLIDWORKS control recovery, SLDPRT publication and independent native acceptance remain open for all four catalogue entries.
