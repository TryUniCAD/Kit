from math import pi as PiValue

from convert.adapters.Fusion.Native.Graph.GraphChecks import SameNumbers
from convert.adapters.Fusion.Native.Graph.GraphValues import (
    NumberValue,
    ObjectFields,
    PointCoords,
)
from convert.adapters.Fusion.Native.Holes.HoleGraphProof import HoleGraphProof
from convert.adapters.Fusion.Native.Holes.Geometry.HoleMeasures import HoleMeasures


# the independently derived blind cut must agree with every physical cache including the full origin inertia tensor
def CheckHoleMass(Proof: HoleGraphProof) -> None:
    Shape = Proof.Shape
    Context = Proof.Source.Context
    Volume, AreaValue, Center, _ = HoleMeasures(Shape)
    Cache = ObjectFields(Context.BodyNode.Fields["cache"])
    SameNumbers(
        (NumberValue(Cache["volume"]), NumberValue(Cache["area"])),
        (Volume / 1000, AreaValue / 100),
    )
    SameNumbers(
        PointCoords(Cache["cog"]), (Center.x / 10, Center.y / 10, Center.z / 10)
    )
    Lengths = (Shape.Width / 10, Shape.Depth / 10, Shape.Height / 10)
    StockCenter = tuple(
        Value / 10 + Length / 2
        for Value, Length in zip(
            (Shape.Origin.x, Shape.Origin.y, Shape.Origin.z), Lengths, strict=True
        )
    )
    ToolCenter = (
        Shape.Position.x / 10,
        Shape.Position.y / 10,
        (Shape.Position.z - Shape.HoleDepth / 2) / 10,
    )
    StockVolume = Lengths[0] * Lengths[1] * Lengths[2]
    ToolVolume = PiValue * (Shape.Radius / 10) ** 2 * Shape.HoleDepth / 10
    ToolVariance = (
        (Shape.Radius / 10) ** 2 / 4,
        (Shape.Radius / 10) ** 2 / 4,
        (Shape.HoleDepth / 10) ** 2 / 12,
    )
    Inertia = tuple(
        StockVolume
        * sum(
            Lengths[Other] ** 2 / 12 + StockCenter[Other] ** 2
            for Other in range(3)
            if Other != Index
        )
        - ToolVolume
        * sum(
            ToolVariance[Other] + ToolCenter[Other] ** 2
            for Other in range(3)
            if Other != Index
        )
        for Index in range(3)
    )
    CrossTerms = tuple(
        -StockVolume * StockCenter[First] * StockCenter[Second]
        + ToolVolume * ToolCenter[First] * ToolCenter[Second]
        for First, Second in ((0, 1), (0, 2), (1, 2))
    )
    SameNumbers(PointCoords(Cache["moi"]), Inertia)
    SameNumbers(PointCoords(Cache["moiOffDiag"]), CrossTerms)
    for NodeValue in (Context.Component, Context.BodyNode):
        if any(
            Value != -1.0
            for Value in ObjectFields(NodeValue.Fields["massProperties"]).values()
        ):
            raise ValueError("Native Hole mass overrides are unqualified")
