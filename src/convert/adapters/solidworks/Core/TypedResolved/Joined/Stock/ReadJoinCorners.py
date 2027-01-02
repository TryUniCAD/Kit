from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.TypedResolved.Lines.LineLoop import LineLoop
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord


# native corner coordinates preserve metre precision and signed zeros that converted display lengths can lose
def ReadJoinCorners(Contour: LineLoop) -> tuple[tuple[float, float], ...]:
    if Contour.OrderValue != (0, 1, 2, 3) or any(
        (Segment.StartValue, Segment.EndValue) != (Index, (Index + 1) % 4)
        for Index, Segment in enumerate(Contour.LinesValue)
    ):
        raise ValueError("joined rectangle needs four ordered adjacent lines")
    Vertices: list[tuple[float, float]] = []
    for Point in Contour.PointsValue:
        Position = NativeRecord(Point.FieldsValue.get("pos"))
        Vertices.append(
            (RequireScalar(Position.get("x")), RequireScalar(Position.get("y")))
        )
    (LowerX, LowerY), Right, (UpperX, UpperY), LeftEdge = Vertices
    if (
        LowerX >= UpperX
        or LowerY >= UpperY
        or Right[0].hex() != UpperX.hex()
        or Right[1].hex() != LowerY.hex()
        or LeftEdge[0].hex() != LowerX.hex()
        or LeftEdge[1].hex() != UpperY.hex()
    ):
        raise ValueError("joined rectangle corners disagree with the ordered axes")
    return tuple(Vertices)
