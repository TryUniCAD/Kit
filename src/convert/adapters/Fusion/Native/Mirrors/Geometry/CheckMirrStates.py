from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.JournalModel import JournalModel
from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from dataclasses import replace as Replace

from convert.adapters.Fusion.Native.Graph.GraphValues import NumberValue
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.adapters.Fusion.Native.SignedPrism.ReadSignedBody import CheckCuboid
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.MakeLiveTable import MakeLiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.ReadPlacedBody import (
    ReadPlacedBody,
)


# predecessor mirror and current naming states must explain every solid from live source dimensions without geometry substitution
def CheckMirrStates(
    Context: ExtrudeContext,
    Feature: NativeNode,
    Shape: RectGeometry,
    History: JournalModel,
    Handles: tuple[int, int],
) -> LiveTable:
    Start = IntegerValue(Feature.Fields["startModelHS"])
    Finish = IntegerValue(Feature.Fields["endModelHS"])
    Current = History.Stream.CurrentStateId
    if (
        not 0 <= Start < Finish <= Current == History.Stream.MaxStateId
        or Context.Extrude.Fields["endModelHS"] != Start
    ):
        raise ValueError(
            "Mirror does not consume its complete preceding extrusion history"
        )
    Lower = (Shape.BasePoint[0] / 10, Shape.BasePoint[1] / 10, 0.0)
    Upper = (
        (Shape.BasePoint[0] + Shape.Width) / 10,
        (Shape.BasePoint[1] + Shape.Depth) / 10,
        NumberValue(Context.Along.Fields["value"]),
    )
    Predicted = (
        (Lower, Upper),
        ((-Upper[0], Lower[1], Lower[2]), (-Lower[0], Upper[1], Upper[2])),
    )
    Previous = None
    for State in (Start, Finish, Current):
        Table = MakeLiveTable(History, State)
        Slots = tuple(
            Value
            for Value in Table.LiveSlots
            if isinstance(Table.Entities[Value], BodyNode)
        )
        Shells = tuple(ReadPlacedBody(Table, Value) for Value in Slots)
        Expected = Handles[:1] if State == Start else Handles
        if len(Shells) != len(Expected) or {Value.EntityTag for Value in Shells} != set(
            Expected
        ):
            raise ValueError(
                "Mirror history body identities do not match exact live serializer handles"
            )
        for Shell in Shells:
            Lower, Upper = Predicted[Handles.index(Shell.EntityTag)]
            _ = CheckCuboid(Table, Shell, Lower, Upper)
        if State != Start:
            Stable = tuple(Replace(Value, StateId=0) for Value in Shells)
            if Previous is not None and Stable != Previous:
                raise ValueError("Mirror current naming state changes final geometry")
            Previous = Stable
    return MakeLiveTable(History, Current)
