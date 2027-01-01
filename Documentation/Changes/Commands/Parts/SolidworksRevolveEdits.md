# Edit the driving angle of a generated revolution

Use `EditPartSizes` with the parameter ID from a [generated one-sided revolution](../../Solidworks/Inspection/Parts/Curves/PrincipalRevolveSolids.md). The value is **radians**. The signed construction axis determines the direction. A reversed Top revolution still takes a positive angle.

```python
from math import radians
from pathlib import Path
from convert import open_document
from convert.api.EditPartSizes import EditPartSizes
from convert.api.PreviewPart import PreviewPart
from interchange.document.Models.DocumentModel import CadDocument

part = open_document("Generated.SLDPRT", include_brep=False)
driver, = part.parameters
edited = EditPartSizes(part, {driver.id: radians(129)})
path = Path("Edited.json")
path.write_text(edited.to_json(), encoding="utf-8")
restored = CadDocument.from_json(path.read_text(encoding="utf-8"))
preview = PreviewPart(restored)
body, = preview.Bodies
volume = body.topology.volume
original = EditPartSizes(restored, {driver.id: driver.value.value})
```

The first edit checks the archive digest and repeats the entire read, including the solid if present. The returned document retains the selected axis, sketch constraints, original dimensions, save identity and digest. It contains neither source bytes nor stale mass properties. Future edits and previews regenerate the original save in memory with its original compression, compare the complete projection, and permit only the linked angle to change. The file path in the save identity is never opened.

Use `preview.Model` and `preview.Bodies` to inspect the analytic boundary, volume in mm³, area in mm² and world centroid in mm. Keep the preview separate from the editable projection. See [why the axis must remain fixed](../../../Gotchas/Conversion/Solidworks/Archive/Metadata/RevolveAngleIsNotALength.md).

This SDK path accepts the single driving D1 of a generated rectangular boss on Right or Top, strictly greater than 10⁻⁸ radians and less than one turn. It excludes vendor saves, cuts, thin walls and multiple end conditions. No edited archive, CLI publication, saved revision or new measurement is authorized.

## Evidence

[Windows SDK data](../../../../re/solidworks/measurements/2026/PrincipalRevolveEdits01.json) at [`aeab9475fce1`](https://github.com/TryUniCAD/Kit/commit/aeab9475fce19215f2136f982428b2c01f96873e) cover two disclosed designs, classic and quick compression, each read with and without a solid. Windows Python 3.13.0 used zlib 1.3.1. All eight edits recovered the original JSON exactly after changing the angle back.

| Support | Original | Edited | Volume (mm³) | Area (mm²) |
| --- | ---: | ---: | ---: | ---: |
| Right, forward | 75° | 129° | 19987.285942039 | 4698.207726951 |
| Top, reversed | 169° | 263° | 69725.053807817 | 13260.194733792 |

Both original classic digests match the [earlier measurements](../../../../re/solidworks/measurements/2026/SdkPrincipalRevolveMacNative01.json). Quick archives compare geometry only. Against the disclosed edited and reopened observations, the largest relative volume difference was below 2.1 × 10⁻¹⁶, the largest relative area difference below 2 × 10⁻¹⁶ and the largest centroid coordinate difference below 4.5 × 10⁻¹⁵ mm. No new SOLIDWORKS session ran. These comparisons confer no held-out credit.

[Shared integration cases](../../../../tests/Convert/Solidworks/RevolveAngles) include damaged inputs, unsupported drivers, invalid angles and JSON round trips. Shared candidate execution is pending.
