# Edit the driving depth of a generated capsule

B08-CapsuleDepth connects [generated capsule reads](../../Solidworks/Inspection/Parts/Curves/GeneratedCapsuleSolids.md) to the existing SDK editor and preview. It accepts a full or design-only read of a supported mixed capsule boss on the Front or Top Plane. Both input unit systems expose D1 in millimetres. Changing this dimension moves the far end of the solid while leaving the four sketch joins and the two arc centres in place.

## Usage

Start with an internal generated candidate. The original source must pass the complete archive and projection checks.

```python
from convert import open_document
from convert.api.EditPartSizes import EditPartSizes
from convert.api.PreviewPart import PreviewPart
from interchange.document.Models.DocumentModel import CadDocument

source = open_document("CapsuleBossTwo.SLDPRT", include_brep=False)
driver, = source.parameters
edited = EditPartSizes(source, {driver.id: 20.25})
saved = edited.to_json()
restored = CadDocument.from_json(saved)
preview = PreviewPart(restored)
print(preview.Bodies[0].topology.volume)
undone = EditPartSizes(restored, {driver.id: float(driver.value.value)})
```

Supply one finite length in millimetres that converts to [at least 10⁻¹⁴ metres](../../../../src/convert/adapters/solidworks/Archive/Construction/Part/Neutral/ReadLength.py) using the actual parameter ID. The [editor](../../../../src/convert/Commands/Qualified/Capsules/SetCapDepth.py) updates D1 and the extrusion definition together. Keep the editable JSON for further changes. The [preview](../../../../src/convert/Commands/Qualified/Capsules/CapPreview.py) returns a separate boundary model and bodies with topology, centroid, surface area, volume and bounds.

## Original and edited states

[Projection](../../../../src/convert/Commands/Qualified/Capsules/CapProjection.py) checks the source bytes and full cold read before retaining the neutral sketch, principal support, single feature, body identity and parameter. The editable JSON excludes the original file bytes, native system folders and derived geometry. It keeps six original point pairs and the depth in metres, as well as the original length unit. A displayed millimetre value can lose a bit during conversion.

[Regeneration](../../../../src/convert/Commands/Qualified/Capsules/NativeCapInput.py) builds the original sketch in its authored unit system and derives its positive semicircles from the two centres and first right join. For millimetre inputs it uses a value that recovers each original metre coordinate exactly. The [original archive and current edit](../../../../src/convert/Commands/Qualified/Capsules/CheckCapEdit.py) must agree with the recorded digest and complete regenerated projections. A replacement sketch, stale depth definition or altered baseline fails verification. The file hash establishes consistency with the recorded input. It does not certify external origin.

## Evidence

At `324ac083a066f558ab3b2827245950e53b4542a9` the Windows SDK made [64 edits and previews](../../../../re/solidworks/measurements/2026/GeneratedCapsuleEdits01.json) from the [32 generated inputs](../../../../re/solidworks/measurements/2026/SharedCapsuleBosses01.json) in both read modes. The inputs include a 1 mm radius with the sketch centre one metre above the local origin. The edits set D1 to 94.3% of the starting value on the original designs and 112.7% on the depth variants.

Every edited JSON document reopened with the same sketch and the requested depth. All 64 reversals restored the exact starting editable JSON. All 32 full reads also restored the identical boundary model. The two read modes produced byte-identical editable and preview JSON for each archive. The maximum relative differences from the analytically calculated volume and area were below 8.29 × 10⁻¹⁴ and 1.11 × 10⁻¹⁴. The largest centroid component difference was below 9 × 10⁻¹⁶ mm.

The [shared integration cases](../../../../tests/Convert/Solidworks/CapsuleEdits) include inconsistent evidence, altered source geometry, invalid lengths and publication refusal. A line and an arc in the same profile require capsule verification even if someone reorders the entities and removes the three capsule metadata keys. Candidate execution and review are separate from the SDK observations.

## Limits

D1 is the only driving dimension in this profile. Radius, straight length and tangent constraints are outside this editor. No generic mixed contour, native slot tool, measured export or SOLIDWORKS edit and reopen is established. Rank 14 remains incomplete.

## Round-trip guard

Construct the preview boundary from the verified six metre pairs. Keep the validation in the native coordinate scale and exercise exact undo in both read and compression modes. [Details](../../../Gotchas/Conversion/Solidworks/Geometry/CapsulePreviewPointScale.md). Shared execution of the new cases is pending.

The [short straight case](../../../Gotchas/Conversion/Solidworks/Geometry/CapsuleStraightLengthPrecision.md) covers a translated profile at the metre precision limit. Compare all six displayed points and both arcs to their native values before validating the sketch in metres. The new depth and undo cases await shared execution. The earlier Windows export does not cover this precision boundary.
