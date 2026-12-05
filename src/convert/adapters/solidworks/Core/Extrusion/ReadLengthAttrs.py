from interchange.Features.FeatureExtrude import ExtrudeEnd

from convert.adapters.solidworks.Core.Extrusion.ReadEndMode import ReadEndMode


# absent extrusion fields on unrelated length bearing features must not become invented native codes
def ReadLengthAttrs(
    KindValue: str,
    LengthMm: float | None,
    CodeValue: int | None,
    IsReversed: bool,
) -> dict[str, object]:
    if LengthMm is None:
        return {}
    Result: dict[str, object] = {
        "length_mm": LengthMm,
        "direction_multiplier": (
            -1 if KindValue in {"cut", "revolve_cut", "hole"} or IsReversed else 1
        ),
    }
    if CodeValue is not None or KindValue in {"join", "cut", "surface"}:
        EndValue = ReadEndMode(CodeValue)
        Result["end_condition"] = (
            EndValue.value if isinstance(EndValue, ExtrudeEnd) else EndValue
        )
    return Result
