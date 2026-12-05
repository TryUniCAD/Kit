from convert.adapters.Fusion.Native.Graph.GraphChecks import SameNumbers
from convert.adapters.Fusion.Native.Graph.GraphValues import (
    NumberValue,
    ObjectFields,
    PointCoords,
)
from convert.adapters.Fusion.Native.Offsets.OffsetProof import OffsetProof
from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.adapters.Fusion.Native.Policy.CheckMassCache import CheckBoxInertia


# final mass caches must follow the live face offset dimensions rather than the original extrusion depth
def CheckOffsetMass(Proof: OffsetProof, Shape: RectGeometry) -> None:
    Context = Proof.Context
    Lengths = (
        Shape.Width / 10,
        Shape.Depth / 10,
        NumberValue(Context.Along.Fields["value"]) + Proof.Distance / 10,
    )
    Center = (
        Shape.BasePoint[0] / 10 + Lengths[0] / 2,
        Shape.BasePoint[1] / 10 + Lengths[1] / 2,
        Lengths[2] / 2,
    )
    Cache = ObjectFields(Context.BodyNode.Fields["cache"])
    SameNumbers(
        (
            NumberValue(Cache["volume"]),
            NumberValue(Cache["area"]),
            *PointCoords(Cache["cog"]),
        ),
        (
            Lengths[0] * Lengths[1] * Lengths[2],
            2
            * (
                Lengths[0] * Lengths[1]
                + Lengths[0] * Lengths[2]
                + Lengths[1] * Lengths[2]
            ),
            *Center,
        ),
    )
    CheckBoxInertia(Context, Lengths, Center)
    if any(
        Value != -1.0
        for Value in ObjectFields(Context.BodyNode.Fields["massProperties"]).values()
    ):
        raise ValueError("Offset body mass overrides are unsupported")
