from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.adapters.Fusion.Native.Mirrors.MirrorProof import MirrorProof
from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from dataclasses import replace as Replace

from convert.adapters.Fusion.Native.Graph.GraphChecks import SameNumbers
from convert.adapters.Fusion.Native.Graph.GraphValues import (
    NumberValue,
    ObjectFields,
    PointCoords,
)
from convert.adapters.Fusion.Native.Policy.CheckMassCache import CheckBoxInertia


# reflection preserves measure while changing origin based cross inertia terms and the signed centroid
def CheckMirrMass(
    Context: ExtrudeContext, Shape: RectGeometry, Proof: MirrorProof
) -> None:
    Lengths = (
        Shape.Width / 10,
        Shape.Depth / 10,
        NumberValue(Context.Along.Fields["value"]),
    )
    Volume = Lengths[0] * Lengths[1] * Lengths[2]
    AreaValue = 2 * (
        Lengths[0] * Lengths[1] + Lengths[0] * Lengths[2] + Lengths[1] * Lengths[2]
    )
    Center = (
        Shape.BasePoint[0] / 10 + Lengths[0] / 2,
        Shape.BasePoint[1] / 10 + Lengths[1] / 2,
        Lengths[2] / 2,
    )
    for BodyValue, Position in (
        (Context.BodyNode, Center),
        (Proof.Result, (-Center[0], Center[1], Center[2])),
    ):
        Cache = ObjectFields(BodyValue.Fields["cache"])
        SameNumbers(
            (
                NumberValue(Cache["volume"]),
                NumberValue(Cache["area"]),
                *PointCoords(Cache["cog"]),
            ),
            (Volume, AreaValue, *Position),
        )
        CheckBoxInertia(Replace(Context, BodyNode=BodyValue), Lengths, Position)
        if any(
            Value != -1.0
            for Value in ObjectFields(BodyValue.Fields["massProperties"]).values()
        ):
            raise ValueError("Mirror body mass overrides are unsupported")
