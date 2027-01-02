from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.TypedResolved.Lines.LineLoop import LineLoop
from convert.adapters.solidworks.Core.TypedResolved.Lines.LineOrder import LineOrder
from convert.adapters.solidworks.Core.TypedResolved.Lines.ReadLinePoint import (
    ReadLinePoint,
)
from convert.adapters.solidworks.Core.TypedResolved.Lines.ReadLineSegment import (
    ReadLineSegment,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeSpan import NativeNodeSpan
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.Revolves.AxisReference import (
    AxisReference,
)
from convert.adapters.solidworks.Core.TypedResolved.Revolves.Profile.ReadAxisLine import (
    ReadAxisLine,
)
from convert.adapters.solidworks.Core.TypedResolved.Revolves.Profile.ReadAxisPoint import (
    ReadAxisPoint,
)
from convert.adapters.solidworks.Core.TypedResolved.Revolves.Profile.ReadRevDims import (
    ReadRevDims,
)
from convert.adapters.solidworks.Core.TypedResolved.Revolves.Profile.RevolveProfile import (
    RevolveProfile,
)


# the generated contour occupies four linked slots and its selected line owns two separate endpoints
def ReadRevProfile(
    SketchValue: ArchiveNode, AxisValue: AxisReference, LinkValue: NativeLink
) -> RevolveProfile:
    Fields = SketchValue.FieldsValue
    Points = NativeRows(Fields.get("points"))
    Lines = NativeRows(Fields.get("lines"))
    if AxisValue.IndexValue != 4 or len(Points) != 6 or len(Lines) != 5:
        raise ValueError(
            "generated revolution needs a closed rectangle and selected axis"
        )
    AxisLine = ReadAxisLine(Lines[4], AxisValue)
    if (AxisLine.StartValue, AxisLine.EndValue) != (4, 5):
        raise ValueError(
            "revolution endpoints do not belong to the separate construction line"
        )
    AxisPoints = {
        Index: ReadAxisPoint(Points[Index], Index, AxisValue.IndexValue)
        for Index in (4, 5)
    }
    Corners = tuple(
        ReadLinePoint(Value, Index) for Index, Value in enumerate(Points[:4])
    )
    Rules = ReadRevDims(SketchValue, LinkValue)
    Targets = tuple(Relation.LineValue for Relation in Rules)
    Edges = tuple(
        ReadLineSegment(Value, Index, References=Targets.count(Index))
        for Index, Value in enumerate(Lines[:4])
    )
    Order = LineOrder(Corners, Edges)
    if Targets != Order:
        raise ValueError("revolution relations must follow the actual contour")
    LoopValue = LineLoop(Corners, Edges, Order, NativeNodeSpan(LinkValue, SketchValue))
    return RevolveProfile(LoopValue, AxisLine, AxisPoints, Rules)
