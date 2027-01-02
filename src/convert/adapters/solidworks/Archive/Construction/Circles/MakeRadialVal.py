from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Construction.Model.GraphValue import ReadRows
from convert.adapters.solidworks.Archive.Construction.Profile.ProfileGraph import (
    ProfileGraph,
)
from convert.adapters.solidworks.Archive.Construction.Circles.NeedCircle import (
    NeedCircle,
)
from convert.adapters.solidworks.Archive.Construction.Circles.MakeArcHandle import (
    MakeArcHandle,
)
from convert.adapters.solidworks.Archive.Construction.Dimensions.MakeLengthParam import (
    MakeLengthParam,
)
from convert.adapters.solidworks.Archive.Construction.Dimensions.MakePoint import (
    MakePoint,
)
from convert.adapters.solidworks.Archive.Construction.SketchDimensions.DimBaseFields import (
    DimBaseFields,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass


# the radial driver must refer to the actual full circle and keep the authored radius because the rounded seam can lose its last bit
def MakeRadialVal(
    GraphValue: ProfileGraph,
    IsDiameter: bool,
    *,
    NameValue: str = "D1",
    ArcIndex: int = 0,
) -> ArchiveNode:
    if type(CastValue(object, IsDiameter)) is not bool:
        raise TypeError("radial mode requires an explicit diameter flag")
    Geometry = NeedCircle(GraphValue)
    RowsValue = ReadRows(Geometry.SketchValue.FieldsValue.get("arcs"))
    if (
        type(CastValue(object, ArcIndex)) is not int
        or not 0 <= ArcIndex < len(RowsValue)
        or RowsValue[ArcIndex].get("arc") is not Geometry.ArcValue.FieldsValue
    ):
        raise ValueError("radial dimension requires its own local arc slot")
    LengthValue = Geometry.RadiusValue * (2 if IsDiameter else 1)
    Parameter = MakeLengthParam(GraphValue.ProfileValue, LengthValue, NameValue)
    FieldsValue = DimBaseFields()
    FieldsValue.update(
        {
            "owner": GraphValue.ProfileValue,
            "_sketch": Geometry.SketchValue,
            "f28": Parameter,
            "f80": 15 if IsDiameter else 3,
            "f90": 2,
            "f94": 0,
            "f98": 0,
            "fa0": 0,
            "g1": 0,
            "g2": 0,
            "dir": MakePoint(XValue=1.0),
            "h1": MakeArcHandle(Geometry.SketchValue, Geometry.ArcValue, ArcIndex),
            "h2": ArchiveNode(
                RuntimeClass("sgEntHandle", 1),
                {"_sketch": None, "idx": 0x777F, "f18": -2, "f1c": -1, "f08": 0},
            ),
        }
    )
    return ArchiveNode(RuntimeClass("sgCircleDim", 1), FieldsValue)
