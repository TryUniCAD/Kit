from convert.adapters.solidworks.Core.Native import NativeFeature, NativePlane


# partial plane observations require the decoded frame to belong to the retained feature span
def PlanePartial(
    Feature: NativeFeature, Plane: NativePlane | None
) -> dict[str, object] | None:
    if (
        Feature.kind.casefold().strip() != "plane"
        or Plane is None
        or Plane.principal
        or Plane.object_id != Feature.object_id
        or Plane.native_stream != Feature.native_stream
        or Feature.native_offset is None
        or Feature.native_end is None
        or Plane.native_offset is None
        or Plane.native_length is None
        or Plane.native_length <= 0
        or not Feature.native_offset <= Plane.native_offset
        or Plane.native_offset + Plane.native_length > Feature.native_end
    ):
        return None
    return {
        "status": "partial_unverified",
        "kind": "plane_frame",
        "support_plane_id": f"sldprt:plane:{Plane.object_id}",
        "reference_plane_ids": tuple(
            f"sldprt:plane:{Identity}" for Identity in Plane.reference_ids
        ),
        "frame_offset": Plane.native_offset,
        "frame_length": Plane.native_length,
        "stream": Plane.native_stream,
    }
