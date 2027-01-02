from collections.abc import Mapping
from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.Native import NativeModel, NativeOperation
from convert.adapters.solidworks.Core.TypedResolved.Chamfers.EdgePicks import EdgePicks
from convert.adapters.solidworks.Core.TypedResolved.Chamfers.PickPoints import (
    KLocalPoint,
    KSideLine,
    PickPoints,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import (
    ReadNativeName,
)
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# the typed mode decides which stored distances are active and four faces name the edge
def BindChamfer(
    Operation: NativeOperation,
    Model: NativeModel,
    NodesValue: Mapping[int, ArchiveNode],
) -> NativeOperation:
    if Operation.kind != "chamfer":
        return Operation
    Fields = NodesValue[Operation.object_id].FieldsValue
    HasSecond = Fields["f8c0"] == 2
    if not HasSecond and Fields["f8c0"] != 18:
        return Operation
    (ItemRow,) = NativeRows(
        RequireNative(Fields["f888"], "suObList").FieldsValue["items"]
    )
    EdgeNode = RequireNative(
        RequireNative(ItemRow["o"], "moCompEdge_c").FieldsValue["entity"], "moEdgeRef_c"
    )
    Surfaces = tuple(
        RequireNative(Surface["f08"])
        for Surface in NativeRows(EdgeNode.FieldsValue["f10"])
    )
    (Producer,) = {ReadProducer(Surface) for Surface in Surfaces}
    (BossStep,) = (Value for Value in Model.operations if Value.object_id == Producer)
    if (
        BossStep.kind != "join"
        or BossStep.length_mm is None
        or BossStep.profile_id is None
        or (BossStep.termination_code, BossStep.direction_code) != (0, 0)
        or len(Surfaces) != 4
    ):
        raise ValueError("a chamfer edge needs four faces of one forward blind boss")
    Sides = ReadSides(NodesValue[BossStep.profile_id])
    Supports = tuple(
        ReadSupport(Surface, Sides, BossStep.length_mm) for Surface in Surfaces
    )
    EdgePoint, FacePoint = PickPoints(
        Supports, tuple(Sides.values()), BossStep.length_mm
    )
    return ReplaceValue(
        Operation,
        mode="two_distances" if HasSecond else "equal_distance",
        length_mm=ReadDistance(Fields["f810"], "D1"),
        second_length_mm=ReadDistance(Fields["f820"], "D3") if HasSecond else None,
        Picks=EdgePicks(
            Producer,
            BossStep.name,
            LiftPoint(EdgePoint, Model, BossStep.profile_id),
            LiftPoint(FacePoint, Model, BossStep.profile_id),
        ),
    )


# every saved face reference keeps the number of the feature that made it
def ReadProducer(Surface: ArchiveNode) -> int:
    Reference = RequireNative(NativeRecord(Surface.FieldsValue["f10"])["f10"], "moFR_c")
    Producer = NativeRecord(Reference.FieldsValue["f10"])["f00"]
    if not isinstance(Producer, int):
        raise ValueError("a chamfer face reference has no producing feature")
    return Producer


# cap numbers select the start or end and side numbers select a sketch line
def ReadSupport(
    Surface: ArchiveNode, Sides: Mapping[object, KSideLine], Depth: float
) -> KSideLine | float:
    Number = Surface.FieldsValue["f38"]
    if Surface.ClassValue.NameValue == "moFromSktEntSurfIdRep_c":
        return Sides[Number]
    if Surface.ClassValue.NameValue != "moEndFaceSurfIdRep_c" or Number not in (0, 1):
        raise ValueError("a chamfer face is not a cap or a sketch side")
    return Depth if Number else 0.0


# persistent line numbers connect each side face to its stored sketch corners
def ReadSides(Profile: ArchiveNode) -> dict[object, KSideLine]:
    Sketch = RequireNative(Profile.FieldsValue["pd_f80"], "sgSketch").FieldsValue
    if Sketch.get("arcs") or Sketch.get("ellipses"):
        raise ValueError("chamfer picks need a boss with straight sides only")
    Points = [
        NativeRecord(NativeRecord(RowValue["point"])["pos"])
        for RowValue in NativeRows(Sketch["points"])
    ]
    Corners = [
        (
            RequireScalar(PointValue["x"]) / 0.001,
            RequireScalar(PointValue["y"]) / 0.001,
        )
        for PointValue in Points
    ]
    Sides: dict[object, KSideLine] = {}
    for RowValue in NativeRows(Sketch["lines"]):
        LineValue = NativeRecord(RowValue["line"])
        First, Other = LineValue["fc8_s"], LineValue["fcc_s"]
        if not isinstance(First, int) or not isinstance(Other, int):
            raise ValueError("a sketch side has no stored corners")
        Sides[LineValue["f08"]] = (Corners[First], Corners[Other])
    return Sides


# a distance comes from the live dimension that the chamfer slot owns
def ReadDistance(Display: object, NameValue: str) -> float:
    (ItemRow,) = NativeRows(RequireNative(Display).FieldsValue["f850"])
    Dimension = RequireNative(RequireNative(ItemRow["o"]).FieldsValue["ff0"])
    Parameter = RequireNative(Dimension.FieldsValue["f28"], "moLengthParameter_c")
    if ReadNativeName(Parameter) != NameValue:
        raise ValueError("a chamfer distance has another dimension name")
    return RequireScalar(Parameter.FieldsValue["f58"]) / 0.001


# sketch coordinates and extrusion distance follow the actual support plane axes
def LiftPoint(
    PointValue: KLocalPoint, Model: NativeModel, ProfileId: int
) -> tuple[float, float, float]:
    (PlaneId,) = (
        Sketch.support_plane_id
        for Sketch in Model.sketches
        if Sketch.object_id == ProfileId
    )
    (Plane,) = (Value for Value in Model.planes if Value.object_id == PlaneId)
    XValue, YValue, ZValue = (
        Plane.origin_mm[Index]
        + PointValue[0] * Plane.u_axis[Index]
        + PointValue[1] * Plane.v_axis[Index]
        + PointValue[2] * Plane.normal[Index]
        for Index in range(3)
    )
    return XValue, YValue, ZValue
