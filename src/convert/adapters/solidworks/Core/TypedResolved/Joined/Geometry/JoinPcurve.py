from convert.Geometry.Revolve.SweepVector import CrossVector, DotVector, OffsetVector
from interchange.brep.Curves.BrepCurves import BrepCurve, LineCurve
from interchange.brep.Curves.BrepPcurves import LinePcurve
from interchange.brep.Surfaces.BrepSurfaces import BrepSurface, PlaneSurface
from interchange.geometry.Models.VectorPlane import PlaneVector


# the trim retains the edge parameter direction because traversal reversal belongs to the coedge
def JoinPcurve(OwnerId: str, Surface: BrepSurface, Curve: BrepCurve) -> LinePcurve:
    if not isinstance(Surface, PlaneSurface) or not isinstance(Curve, LineCurve):
        raise ValueError("joined solid trims require straight edges on planes")
    AxisU = Surface.reference_direction
    AxisV = CrossVector(Surface.normal, AxisU)
    Delta = OffsetVector(Curve.origin, Surface.origin, -1.0)
    return LinePcurve(
        f"{OwnerId}-trim",
        PlaneVector(DotVector(Delta, AxisU), DotVector(Delta, AxisV)),
        PlaneVector(
            DotVector(Curve.direction, AxisU), DotVector(Curve.direction, AxisV)
        ),
    )
