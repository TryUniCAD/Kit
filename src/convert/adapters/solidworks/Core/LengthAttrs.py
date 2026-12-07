from convert.adapters.solidworks.Core.Extrusion.ReadEndMode import ReadEndMode
from interchange.Features.FeatureExtrude import ExtrudeEnd
from convert.adapters.solidworks.Core.Native import NativeOperation


# owned extent metadata must keep primary secondary and start lengths distinct from unrelated feature radii
def LengthAttrs(Operation: NativeOperation, IsReversed: bool) -> dict[str, object]:
    Result: dict[str, object] = {}
    if Operation.length_mm is not None:
        EndMode = ReadEndMode(Operation.termination_code)
        Result.update(
            {
                "length_mm": Operation.length_mm,
                "direction_multiplier": (
                    -1
                    if Operation.kind in {"cut", "revolve_cut", "hole"} or IsReversed
                    else 1
                ),
                "end_condition": (
                    EndMode.value if isinstance(EndMode, ExtrudeEnd) else EndMode
                ),
            }
        )
    if Operation.start_offset_mm is not None:
        Result["start_offset_mm"] = Operation.start_offset_mm
        Result["start_condition"] = "offset"
    if Operation.second_length_mm is not None:
        Result["second_length_mm"] = Operation.second_length_mm
    if Operation.second_termination_code is not None:
        Result["second_termination_code"] = Operation.second_termination_code
        Result["both_directions"] = True
    return Result
