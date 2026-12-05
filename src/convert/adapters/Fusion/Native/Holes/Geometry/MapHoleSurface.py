from math import sqrt as SquareRoot

from convert.adapters.Fusion.Native.Graph.GraphChecks import SameNumbers
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.ConeNode import ConeNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.FaceNode import FaceNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.PlaneNode import PlaneNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Planar.RequireLive import RequireLive
from convert.Formats.Fusion.BrepCodec.Journal.Planar.StableRef import StableRef
from interchange.brep.Surfaces.BrepSurfaces import (
    BrepSurface,
    CylinderSurface,
    PlaneSurface,
)
from interchange.geometry.Models.VectorSpace import SpaceVector


# analytic surfaces preserve the complete measured frame and reject unqualified cone or bounded surface branches
def MapHoleSurface(Table: LiveTable, FaceRef: int, Identity: str) -> BrepSurface:
    FaceValue = RequireLive(Table, FaceRef, FaceNode)
    SurfaceRef = StableRef(Table, FaceValue.Surface)
    Surface = Table.Entities[SurfaceRef]
    Attributes = {"fusion.asm.surface_slot": SurfaceRef}
    if isinstance(Surface, PlaneNode):
        SameNumbers(
            (
                sum(Value * Value for Value in Surface.Normal),
                sum(Value * Value for Value in Surface.ReferenceAxis),
                sum(
                    First * Second
                    for First, Second in zip(
                        Surface.Normal, Surface.ReferenceAxis, strict=True
                    )
                ),
            ),
            (1, 1, 0),
        )
        if Surface.ReversedV or any(
            Value is not None
            for Value in (
                Surface.ULower,
                Surface.UUpper,
                Surface.VLower,
                Surface.VUpper,
            )
        ):
            raise ValueError("Hole plane has an unqualified parameter domain")
        return PlaneSurface(
            Identity,
            SpaceVector(*(Value * 10 for Value in Surface.OriginCm)),
            SpaceVector(*Surface.Normal),
            SpaceVector(*Surface.ReferenceAxis),
            attributes=Attributes,
        )
    if not isinstance(Surface, ConeNode):
        raise ValueError("Hole face has an unqualified surface type")
    SameNumbers(
        (
            Surface.SineAngle,
            Surface.CosineAngle,
            Surface.EllipseRatio,
            abs(Surface.AxisVector[2]),
            *Surface.AxisVector[:2],
            Surface.MajorAxisCm[2],
        ),
        (0, 1, 1, 1, 0, 0, 0),
    )
    Radius = SquareRoot(sum(Value * Value for Value in Surface.MajorAxisCm))
    SameNumbers((Surface.UScaleCm,), (Radius,))
    if (
        Radius <= 0
        or Surface.Reversed
        or any(
            Value is not None
            for Value in (
                Surface.EllipseLower,
                Surface.EllipseUpper,
                Surface.ULower,
                Surface.UUpper,
                Surface.VLower,
                Surface.VUpper,
            )
        )
    ):
        raise ValueError("Hole cylinder has an unqualified parameter domain")
    return CylinderSurface(
        Identity,
        SpaceVector(*(Value * 10 for Value in Surface.OriginCm)),
        SpaceVector(*Surface.AxisVector),
        SpaceVector(*(Value / Radius for Value in Surface.MajorAxisCm)),
        Radius * 10,
        attributes=Attributes,
    )
