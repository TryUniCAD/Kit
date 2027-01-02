# Straight slot previews

Use `PreviewSlot` to build a Front plane sketch and a forward blind extrusion without a CAD application. All distances are in millimetres. Heading is the angle in radians from positive X to the line from the fixed start centre to the end centre. Supply a heading from −π to π, inclusive.

```python
from dataclasses import replace

from convert.api.PreviewSlot import PreviewSlot, StraightSlot
from interchange.geometry.Models.VectorPlane import PlaneVector

design = StraightSlot(
    StartCenter=PlaneVector(0.0, 0.0),
    Width=10.0,
    Length=30.0,
    LengthMode="centers",
    Heading=0.0,
    Depth=6.0,
)
initial = PreviewSlot(design)
narrow = PreviewSlot(replace(design, Width=6.0))
fixed_span = replace(design, LengthMode="overall", Length=40.0)
longer_axis = PreviewSlot(replace(fixed_span, Width=6.0))
```

Both initial designs have a 30 mm axis and a 40 mm overall length. With a 6 mm width, `narrow.OverallLength` is 36 mm and `longer_axis.CenterSpacing` is 34 mm. The independent length must be explicit. Overall length must exceed width. The preview rejects nonfinite inputs, collapsed edges, nonpositive dimensions and placements that lose the precision needed for distinct tangent joins.

`Profile` contains a construction line and its midpoint, then one closed perimeter of two sides and two outward semicircles. The midpoint is a construction aid chosen for this sketch. `Model`, `Topology` and `Centroid` describe the six-face solid. Edit the immutable `Design` and call the function again to regenerate all three. No recorded geometry is required.

[Slot driver precision](../../../../../Gotchas/Conversion/Solidworks/Readers/Sketch/SlotDriverPrecision.md) covers an exact integer boundary and the effect of host cosine differences. The preview rejects integers that would change value. Its centre and rim projections use the same decimal angle calculation as the spline caps, now shared under `convert.Geometry.Planar`. Planar bounds come from the two centres and the radius. Other trim and capsule callers retain their existing defaults. The Windows results below predate this change.

## Evidence

Windows SDK fe8803ad584a490ee337518fb084d630a0c909bd produced 70 previews on each of Python 3.13.0 and 3.14.6. All 70 SHA-256 pairs and ten restores per runtime matched. At 30 mm centre spacing the 10 to 6 mm width edit retained that spacing. Holding the 40 mm overall length moved the far centre to 34 mm. This covers authored geometry only. No native session, saved slot inference or catalogue credit. SDK efbe51149c3f983175b2328818e43c0f19e9c625 reproduced all 140 files byte for byte with the spatial precision and sketch closure checks.

Five placements included an oblique axis, a reversed direction and a vertical axis. Each used two length conventions, five independent edits and a restoration. For every preview, the section area is the width times the centre spacing plus a disc of radius half the width. The surface adds two sections to the perimeter times depth. Maximum absolute differences against the input calculations were 9.10 × 10⁻¹³ mm³ for volume, 2.28 × 10⁻¹³ mm² for surface area and 5.78 × 10⁻¹⁵ mm for a bound. Every solid had one shell, six faces, twelve edges and eight vertices.

The [catalogue geometry](https://github.com/TryUniCAD/Kit/blob/d22adeeec57ec18f1a5dedcb835ddf8b8b4b5e35/re/automation/CaptureTools/Catalogue/Recipes/SketchGeometry.py#L141-L151) gives the axis from (0, 0) to (30, 0). The preview reproduced section areas of 300 + 25π and 180 + 9π mm². The extra depth is for this preview only. For the [published Front capsule](GeneratedCapsuleSolids.md), both conventions reproduced the generated solid's volume, area and bounds. Centroid components differed by at most 4.45 × 10⁻¹⁶ mm. These inputs are disclosed examples.

The [integration cases](../../../../../../tests/Convert/Solidworks/StraightSlots) exercise sketch joins, construction membership, topology, driver edits, exact undo and invalid inputs through the shared queue.

[Spatial edge tolerance](../../../../../Gotchas/Conversion/Solidworks/Readers/Sketch/SlotEdgePrecision.md) can exceed the nominal planar tolerance. The additional refusal checks cover translated joins and extreme depths.

The [length mode check](../../../../../Gotchas/Ci/Analysis/SlotLengthLiteralNarrowing.md) validates caller input before the typed calculation. The independently evaluated arc endpoints must join their intended neighbours.

## Limits

The [saved slot reader](../../../Archive/Sketches/SavedSketchPatternRecords.md) has separate evidence. [Cap order](../../../../../Gotchas/Solidworks/Archive/Sketches/SlotCapOrder.md) cannot determine axis direction. The preview makes no claim about the saved axis point, length flag, identifiers, native constraints, dimension references or slot manager. It does not publish an SLDPRT or establish native edit and reopen support.
