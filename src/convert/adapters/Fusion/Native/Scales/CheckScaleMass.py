from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import SameNumbers
from convert.adapters.Fusion.Native.Graph.GraphValues import (
    NumberValue,
    ObjectFields,
    PointCoords,
)
from convert.adapters.Fusion.Native.Policy.CheckMassCache import CheckBoxInertia
from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.adapters.Fusion.Native.Scales.ScaleGraphProof import ScaleGraphProof


# physical caches must independently agree with the live scaled dimensions origin center and full origin based inertia tensor
def CheckScaleMass(
    Context: ExtrudeContext, Shape: RectGeometry, Proof: ScaleGraphProof
) -> None:
    Lengths = (
        Shape.Width * Proof.Factors.x / 10,
        Shape.Depth * Proof.Factors.y / 10,
        NumberValue(Context.Along.Fields["value"]) * Proof.Factors.z,
    )
    Center = (
        Proof.Center.x / 10
        + Proof.Factors.x * (Shape.BasePoint[0] / 10 - Proof.Center.x / 10)
        + Lengths[0] / 2,
        Proof.Center.y / 10
        + Proof.Factors.y * (Shape.BasePoint[1] / 10 - Proof.Center.y / 10)
        + Lengths[1] / 2,
        Proof.Center.z / 10
        + Proof.Factors.z * (0.0 - Proof.Center.z / 10)
        + Lengths[2] / 2,
    )
    Volume = Lengths[0] * Lengths[1] * Lengths[2]
    AreaValue = 2 * (
        Lengths[0] * Lengths[1] + Lengths[0] * Lengths[2] + Lengths[1] * Lengths[2]
    )
    Cache = ObjectFields(Context.BodyNode.Fields["cache"])
    SameNumbers(
        (NumberValue(Cache["volume"]), NumberValue(Cache["area"])), (Volume, AreaValue)
    )
    SameNumbers(PointCoords(Cache["cog"]), Center)
    CheckBoxInertia(Context, Lengths, Center)
    if any(
        Value != -1.0
        for Value in ObjectFields(Context.BodyNode.Fields["massProperties"]).values()
    ):
        raise ValueError("Native Scale body mass overrides are unsupported")
