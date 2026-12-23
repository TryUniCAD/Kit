from collections.abc import Mapping
from convert.Formats.Fusion.Moves.MoveRecords import (
    MoveRecord,
    RequireFields,
    ResolveField,
)
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef

# only measured parametric body translations enter the bound move projection
KMoveFeature = "64E40C8E-E564-469C-8690-5C4E77C1B02C"


# alternate native move methods and coordinate spaces must not become baked translations
def ReadMoveNodes(
    Graph: Mapping[int, MoveRecord], FeatureId: int
) -> tuple[MoveRecord, MoveRecord]:
    Feature = Graph.get(FeatureId)
    if Feature is None:
        raise ValueError("Fusion Move feature is missing")
    if Feature.ClassName != "DcMoveFeature":
        raise ValueError("Fusion Move has no typed feature")
    RequireFields(
        Feature,
        {
            "isActive": True,
            "isEdited": False,
            "isEliminated": False,
            "isSuppressed": False,
            "isImplicitlySuppressed": False,
            "isZombieFeature": False,
            "bDisabled": False,
        },
    )
    Status = ResolveField(Graph, Feature, "status", "DcStatus")
    RequireFields(Status, {"statusType": 0})
    Matrix = ResolveField(Graph, Feature, "dcMoveMatrix", "DcMoveMatrix")
    RequireFields(
        Matrix,
        {
            "rFeature": LocalRef(FeatureId),
            "rParentFeature": LocalRef(FeatureId),
            "isActive": True,
            "isEdited": False,
            "isEliminated": False,
            "moveMethodType": 0,
            "moveDirectionType": 1,
            "alignAngle": 0.0,
            "alignSense": 0,
            "point2PositionCSType": 1,
            "translateSharedFirstComponentFrame": False,
            **{
                FieldName: None
                for FieldName in (
                    "alignGeometryOrigin",
                    "alignGeometryTarget",
                    "alignOriginDataRef",
                    "alignPointOrigin",
                    "alignPointTarget",
                    "alignTargetDataRef",
                    "point2PointOrigin",
                    "point2PointTarget",
                    "point2PositionPoint",
                    "rotateAngle",
                    "rotateAxis",
                    "translateAnchorOccRef",
                    "translateAxis",
                    "translateDistance",
                )
            },
        },
    )
    return Feature, Matrix
