from dataclasses import replace as ReplaceValue
from typing import cast as CastValue

from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.GeometryConics import EllipseGeometry
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from interchange.geometry.Models.VectorPlane import PlaneVector


# the sign of each centre or direction coordinate is part of the authored conic
def ProfileVector(Point: PlaneVector) -> PlaneVector:
    if type(CastValue(object, Point)) is not PlaneVector:
        raise TypeError("Conic coordinates require a planar vector")
    return PlaneVector(RequireScalar(Point.x), RequireScalar(Point.y))


# the radial driver stores the full displayed value while the analytic sketch always stores a radius
def BindProfile(
    Document: CadDocument,
    Geometry: CircleGeometry | EllipseGeometry,
    Diameter: bool | None,
) -> CadDocument:
    (Profile,) = Document.sketches
    (Entity,) = Profile.entities
    if type(Geometry) is not type(Entity.geometry):
        raise ValueError("The full conic must keep its original geometry type")
    if type(Geometry) is EllipseGeometry:
        if Diameter is not None:
            raise ValueError("An ellipse cannot own a circle dimension")
        Curve = EllipseGeometry(
            ProfileVector(Geometry.center),
            ProfileVector(Geometry.major_axis),
            RequireScalar(Geometry.major_radius),
            RequireScalar(Geometry.minor_radius),
        )
        Changed = ReplaceValue(
            Profile, entities=(ReplaceValue(Entity, geometry=Curve),)
        )
        return ReplaceValue(Document, sketches=(Changed,))
    if type(Geometry) is not CircleGeometry:
        raise TypeError("Profile edit requires a circle or ellipse")
    if Diameter is not None and type(CastValue(object, Diameter)) is not bool:
        raise TypeError("The diameter option must be boolean")
    Radial, Fixed = Profile.constraints
    IsDiameter = Radial.kind == "diameter" if Diameter is None else Diameter
    KindValue = "diameter" if IsDiameter else "radius"
    Relation = ReplaceValue(
        Radial,
        id=Radial.id.removesuffix(Radial.kind) + KindValue,
        kind=KindValue,
    )
    Radius = RequireScalar(Geometry.radius)
    Circle = CircleGeometry(ProfileVector(Geometry.center), Radius)
    SketchValue = ReplaceValue(
        Profile,
        entities=(ReplaceValue(Entity, geometry=Circle),),
        constraints=(Relation, Fixed),
    )
    Length = Radius * (2 if IsDiameter else 1)
    return ReplaceValue(
        Document,
        sketches=(SketchValue,),
        parameters=tuple(
            (
                ReplaceValue(Driver, value=ReplaceValue(Driver.value, value=Length))
                if Driver.id == Radial.parameter_id
                else Driver
            )
            for Driver in Document.parameters
        ),
    )
