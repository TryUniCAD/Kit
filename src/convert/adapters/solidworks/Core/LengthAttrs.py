from convert.adapters.solidworks.Core.Native import NativeOperation


# owned extent metadata must keep primary secondary and start lengths distinct from unrelated feature radii
def LengthAttrs(Operation: NativeOperation, IsReversed: bool) -> dict[str, object]:
    Result: dict[str, object] = {}
    if Operation.kind in {"chamfer", "shell"}:
        if Operation.length_mm is None:
            return {}
        FieldName = "distance_mm" if Operation.kind == "chamfer" else "thickness_mm"
        return {FieldName: Operation.length_mm}
    if Operation.length_mm is not None:
        Result.update(
            {
                "length_mm": Operation.length_mm,
                "direction_multiplier": (
                    -1
                    if Operation.kind in {"cut", "revolve_cut", "hole"} or IsReversed
                    else 1
                ),
                "end_condition": (
                    "blind"
                    if Operation.termination_code == 0
                    else (
                        "mid_plane"
                        if Operation.termination_code == 6
                        else f"native:{Operation.termination_code}"
                    )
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
