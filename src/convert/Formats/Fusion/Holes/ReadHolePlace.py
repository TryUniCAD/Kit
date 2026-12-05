from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    EmptyFields,
    RequireFields,
    SameNumbers,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import (
    NumberValue,
    ObjectFields,
    PointCoords,
)
from convert.Formats.Fusion.BrepCodec.Journal.Planar.FaceBoundary import FaceBoundary
from convert.Formats.Fusion.Holes.HoleIntentProof import HoleIntentProof
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.geometry.Models.VectorSpace import SpaceVector


# the measured flat blind point branch derives physical inward drilling from its owned support frame while retaining the distinct outward source vector
def ReadHolePlace(
    Proof: HoleIntentProof, Boundary: FaceBoundary
) -> tuple[Transform, PlaneVector, SpaceVector, SpaceVector]:
    Feature = Proof.Feature
    RequireFields(
        Feature,
        {
            "holeType": 0,
            "HoleTapType": 0,
            "bThroughAll": False,
            "isFlipDir": False,
            "bInside1": True,
            "bInside2": True,
            "bUseFastener": False,
            "extendFaceOption": 1,
            "originRefType": 0,
            "taperDepthTol": 0.0,
            "rCBDepth": None,
            "rCBDiameter": None,
            "rCSAngle": None,
            "rCSDiameter": None,
            "rThreadFeature": None,
            "rOriginGeomRef": None,
            "rRefDim1": None,
            "rRefDim2": None,
            "rRefObj1": None,
            "rRefObj2": None,
        },
    )
    EmptyFields(
        Feature,
        ("origins2IDs", "rToEntityRefs", "dcBodies", "cachedDcBodies", "removedBodies"),
    )
    RequireFields(
        Proof.Origin, {"refType": 17, "pickPtParam": None, "boundingboxIndex": 0}
    )
    RequireFields(Proof.AxisValue, {"refType": 19, "axisTrackType": 8, "resizeType": 0})
    if (
        Proof.Origin.Fields["param"] != Proof.AxisValue.Fields["param"]
        or Boundary.Reversed
        or Boundary.Surface.ReversedV
        or Boundary.Surface.Normal != (0.0, 0.0, 1.0)
        or Boundary.Surface.ReferenceAxis != (1.0, 0.0, 0.0)
    ):
        raise ValueError(
            "Hole support orientation or point vector parameters are outside the measured branch"
        )
    for NodeValue in (Proof.Origin, Proof.AxisValue):
        if ObjectFields(NodeValue.Fields["tangentPointData"]) != {
            "tangentPointParam0": -1.0,
            "tangentPointParam1": -1.0,
            "tangentPointParam2": -1.0,
        }:
            raise ValueError("Hole placement has unsupported tangent controls")
    Offset = ObjectFields(Proof.Origin.Fields["param"])
    if set(Offset) != {"x", "y"}:
        raise ValueError("Hole selected point lacks its complete planar coordinates")
    PointValue = PointCoords(Proof.Origin.Fields["point3d"])
    AxisLine = ObjectFields(Proof.AxisValue.Fields["line3d"])
    SameNumbers(PointCoords(AxisLine["pointOnLine"]), PointValue)
    SameNumbers(PointCoords(AxisLine["parametricDirection"]), Boundary.Surface.Normal)
    FrameValue = Transform(
        origin=SpaceVector(*(Value * 10 for Value in Boundary.Surface.OriginCm))
    )
    Coordinates = PlaneVector(
        NumberValue(Offset["x"]) * 10, NumberValue(Offset["y"]) * 10
    )
    Position = SpaceVector(*(Value * 10 for Value in PointValue))
    SameNumbers(
        (Position.x, Position.y, Position.z),
        (
            FrameValue.origin.x + Coordinates.x,
            FrameValue.origin.y + Coordinates.y,
            FrameValue.origin.z,
        ),
    )
    return (
        FrameValue,
        Coordinates,
        Position,
        SpaceVector(*(-Value for Value in Boundary.Surface.Normal)),
    )
