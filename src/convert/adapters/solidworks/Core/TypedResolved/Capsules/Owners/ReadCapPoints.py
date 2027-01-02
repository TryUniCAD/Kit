from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import FieldInt
from convert.adapters.solidworks.Core.TypedResolved.Lines.CheckLineEntity import (
    CheckLineEntity,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# each join belongs to one line and one arc while the two centres retain independent creation order
def ReadCapPoints(Sketch: ArchiveNode) -> tuple[tuple[float, float], ...]:
    Handles: set[ArchiveNode] = set()
    Points: list[tuple[float, float]] = []
    Records = NativeRows(Sketch.FieldsValue.get("points"))
    for Index, (Record, Creation) in enumerate(
        zip(Records, (1, 2, 3, 4, 6, 5), strict=True)
    ):
        Point = NativeRecord(Record.get("point"))
        CheckLineEntity(Point)
        IsCenter = Index >= 4
        if (
            FieldInt(Record, "kind") != 0
            or FieldInt(Point, "f08") != 0
            or FieldInt(Point, "f0c") != Creation
            or FieldInt(Point, "pflags") != 30
            or FieldInt(Point, "fe4") != 0
            or FieldInt(Point, "fe8") != (1 if IsCenter else 2)
            or FieldInt(Point, "fec") != int(IsCenter)
            or FieldInt(Point, "has_jet") != 0
            or FieldInt(Point, "ff0") != 0
            or FieldInt(Point, "f108") != -2
        ):
            raise ValueError("capsule point has another role or creation identity")
        Position = NativeRecord(Point.get("pos"))
        Points.append(
            (RequireScalar(Position.get("x")), RequireScalar(Position.get("y")))
        )
        if IsCenter:
            if Point["h1"] is not None or Point["h2"] is not None:
                raise ValueError("capsule centres cannot own endpoint handles")
            continue
        for Handle, Target in (
            (RequireNative(Point.get("h1"), "sgLineHandle"), Index // 2),
            (RequireNative(Point.get("h2"), "sgArcHandle"), int(Index in (0, 3))),
        ):
            if (
                Handle in Handles
                or FieldInt(Handle.FieldsValue, "idx") != Target
                or FieldInt(Handle.FieldsValue, "f1c") != -1
                or FieldInt(Handle.FieldsValue, "f08") != 0
            ):
                raise ValueError(
                    "capsule endpoint requires separate incident segment handles"
                )
            Handles.add(Handle)
    return tuple(Points)
