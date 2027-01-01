from convert.adapters.solidworks.Archive.Construction.Geometry.PlacePoint import (
    PlacePoint,
)
from convert.adapters.solidworks.Archive.Construction.PlanarMates.CompRefFields import (
    CompRefFields,
)
from convert.adapters.solidworks.Archive.Construction.Profile.ProfileGraph import (
    ProfileGraph,
)
from convert.adapters.solidworks.Archive.Construction.Revolves.Neutral.RevolvePlan import (
    RevolvePlan,
)
from convert.adapters.solidworks.Archive.Construction.Sketch.MakeLineHandle import (
    MakeLineHandle,
)
from convert.adapters.solidworks.Archive.Construction.Sketch.RequirePolygon import (
    RequirePolygon,
)
from convert.adapters.solidworks.Archive.Construction.SketchDimensions.ReadPointPair import (
    ReadPointPair,
)
from convert.adapters.solidworks.Archive.Construction.System.PartSystem import (
    PartSystem,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import FieldInt


# the axis must select the actual construction line and its ordered endpoints in the generated sketch
def MakeRevAxisRef(
    SystemValue: PartSystem,
    ProfileValue: ProfileGraph,
    AxisValue: ArchiveNode,
    PlanValue: RevolvePlan,
) -> ArchiveNode:
    Geometry = RequirePolygon(ProfileValue.GeometryValue)
    AxisFields = AxisValue.FieldsValue
    if (
        ProfileValue.ProfileValue.FieldsValue.get("owner") is not SystemValue.RootValue
        or len(Geometry.LineValues) != 5
        or len(Geometry.PointValues) != 6
        or Geometry.LineValues[-1] is not AxisValue
        or AxisValue.ClassValue != RuntimeClass("sgLine", 1)
        or AxisFields.get("_sketch") is not Geometry.SketchValue
        or AxisFields.get("_start") is not Geometry.PointValues[-2]
        or AxisFields.get("_end") is not Geometry.PointValues[-1]
        or ReadPointPair(Geometry.PointValues[-2]) != PlanValue.AxisStart
        or ReadPointPair(Geometry.PointValues[-1]) != PlanValue.AxisEnd
        or FieldInt(AxisFields, "f54") & 8 == 0
        or FieldInt(AxisFields, "f20") != 0
    ):
        raise ValueError(
            "revolve axis reference requires its actual generated local profile and line"
        )
    Component = ArchiveNode.RequireNode(SystemValue.RootValue.FieldsValue["f990"])
    FieldsValue = CompRefFields(Component)
    FieldsValue.update(
        {
            "ff0": {
                "f00": FieldInt(ProfileValue.ProfileValue.FieldsValue, "f08"),
                "f08": 2592000,
            },
            "f0f8": MakeLineHandle(
                Geometry.SketchValue, AxisValue, len(Geometry.LineValues) - 1
            ),
            "f100": FieldInt(AxisFields, "f08"),
        }
    )
    SelectedValue = ArchiveNode(RuntimeClass("moCompSketchEntHandle_c", 1), FieldsValue)
    Along, Across = PlanValue.AxisStart
    StartValue = (Along, Across, 0.0)
    FrameValue = ProfileValue.FrameValue
    if PlanValue.AxisValue != "z":
        StartValue = PlacePoint(FrameValue, StartValue)
    return ArchiveNode(
        RuntimeClass("moLineRef_w", 1),
        {
            "f58": SelectedValue,
            "f60": None,
            "f68": 0,
            "f6c": 0,
            "f08": 101,
            "has_f10": 0,
            "has_f18": 0,
            "f0c": -1,
            "f20": 0,
            "f74": -12345,
            "f78": -12345,
            "f7c": -12345,
            "f50": 0,
            "f70": 19000,
            "f34": 0,
            "f30": 0,
            "f98": 0,
            "f38": -1,
            "root": dict(zip("xyz", StartValue, strict=True)),
            "axis": dict(zip("xyz", FrameValue.AxisV, strict=True)),
            "flag": 0,
            "u": 0.0,
            "v": PlanValue.AxisEnd[1] - PlanValue.AxisStart[1],
        },
    )
