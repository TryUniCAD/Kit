from interchange.brep.Topology.BrepModel import BrepModel
from interchange.brep.Topology.BrepTopology import BrepFace
from interchange.geometry.Models.Transform import KTransformIdentity


# topology ownership must start at the exact design body rather than collecting unrelated compatible vertices
def ReadMirrFaces(
    Model: BrepModel, DesignId: str
) -> tuple[dict[str, frozenset[str]], tuple[BrepFace, ...]]:
    Bodies = tuple(Value for Value in Model.bodies if Value.design_body_id == DesignId)
    if (
        len(Bodies) != 1
        or Bodies[0].transform != KTransformIdentity
        or Bodies[0].wire_ids
        or Bodies[0].vertex_ids
    ):
        raise ValueError("mirror requires one untransformed closed body per result")
    RegionIds = frozenset(Bodies[0].region_ids)
    Regions = tuple(Value for Value in Model.regions if Value.id in RegionIds)
    ShellUseIds = frozenset(
        Identity for Value in Regions for Identity in Value.shell_use_ids
    )
    ShellUses = tuple(Value for Value in Model.shell_uses if Value.id in ShellUseIds)
    ShellIds = frozenset(Value.shell_id for Value in ShellUses)
    Shells = tuple(Value for Value in Model.shells if Value.id in ShellIds)
    FaceUseIds = frozenset(
        Identity for Value in Shells for Identity in Value.face_use_ids
    )
    FaceUses = tuple(Value for Value in Model.face_uses if Value.id in FaceUseIds)
    FaceIds = frozenset(Value.face_id for Value in FaceUses)
    Faces = tuple(Value for Value in Model.faces if Value.id in FaceIds)
    if (
        (len(Regions), len(ShellUses), len(Shells), len(FaceUses), len(Faces))
        != (1, 1, 1, 6, 6)
        or any(not Value.solid for Value in Regions)
        or any(Value.reversed for Value in ShellUses)
        or any(not Value.closed for Value in Shells)
        or any(Value.reversed for Value in FaceUses)
        or any(not Value.same_sense for Value in Faces)
    ):
        raise ValueError("mirror result ownership is not one closed six face solid")
    return {
        "bodies": frozenset(Value.id for Value in Bodies),
        "regions": RegionIds,
        "shell_uses": ShellUseIds,
        "shells": ShellIds,
        "face_uses": FaceUseIds,
        "faces": FaceIds,
    }, Faces
