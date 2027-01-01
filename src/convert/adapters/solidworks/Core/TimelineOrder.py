from collections.abc import Mapping

from convert.adapters.solidworks.Core.Native import NativeFeature, NativeOperation


# a consumed sketch can be filed after its hole but the public dependency must point backward
def TimelineOrder(
    Features: tuple[NativeFeature, ...], Operations: Mapping[int, NativeOperation]
) -> tuple[NativeFeature, ...]:
    Result: list[NativeFeature] = []
    for Feature in Features:
        Previous = Result[-1] if Result else None
        Operation = Operations.get(Previous.object_id) if Previous else None
        if (
            Previous is not None
            and Operation is not None
            and Operation.kind == "hole"
            and Operation.profile_id == Feature.object_id
            and Feature.kind == "Sketch"
            and Previous.native_end is not None
            and Previous.native_end == Feature.native_offset
        ):
            Result.insert(len(Result) - 1, Feature)
        else:
            Result.append(Feature)
    return tuple(Result)
