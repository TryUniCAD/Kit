from convert.adapters.solidworks.Archive.Construction.Capsules.Sketch.CapsuleGraph import (
    CapsuleGraph,
)


# the blind boss needs one four edge path with actual endpoint identity independent of the two arc centre nodes
def CheckCapRing(Graph: CapsuleGraph) -> None:
    First, Second = Graph.LineValues
    Right, LeftSide = Graph.ArcValues
    Points = Graph.PointValues
    Boundary = Graph.BoundaryValue
    if (
        len(Points) != 6
        or len({id(Point) for Point in Points}) != 6
        or len({id(EdgeValue) for EdgeValue in Boundary}) != 4
        or Boundary != (First, Right, Second, LeftSide)
        or any(
            Point.FieldsValue.get("_sketch") is not Graph.SketchValue
            for Point in Points
        )
    ):
        raise ValueError("Capsule requires six local points and four distinct edges")
    for Index, Segment in enumerate(Boundary):
        Fields = Segment.FieldsValue
        if (
            Fields.get("_sketch") is not Graph.SketchValue
            or Fields.get("ext") is not None
            or Fields.get("_start") is not Points[Index]
            or Fields.get("_end") is not Points[(Index + 1) % 4]
        ):
            raise ValueError("Capsule endpoints must join in the same sketch")
    for Curve, Centre in ((Right, Points[5]), (LeftSide, Points[4])):
        Fields = Curve.FieldsValue
        if (
            Fields.get("_center") is not Centre
            or Fields.get("fd8") != 1
            or Fields.get("fe0") != -2
        ):
            raise ValueError(
                "Capsule requires ordinary positive arcs with local centres"
            )
