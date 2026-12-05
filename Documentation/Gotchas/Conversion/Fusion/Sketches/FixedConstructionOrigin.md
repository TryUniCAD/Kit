# Intrinsic Fusion origins can be construction points

Expected: construction helper points remain inadmissible as editable FreeCAD axis endpoints.

Observed after main `67b81dd9fd19eef4486f3d67e381efb38a5b3d75`: Fusion's intrinsic fixed origin is explicitly construction geometry. A blanket construction-point rejection also rejects the saved axis controls and the independent sketch in the expression-depth control.

Permit this state only when `IsFixedOrigin` verifies the fixed point, zero local coordinates, intrinsic-origin marker, Fusion provenance, and matching native identity. Retain the construction rejection for movable points. Preserve the origin construction flag in the emitted archive and verify archive readback and direction contrasts.

[Queue failure](https://github.com/TryUniCAD/Kit/actions/runs/47519619014) and [repair](../../../../Changes/Research/Encoder/Desktop/DesktopQueueIntegrationRepair.md).
