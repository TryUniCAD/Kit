from dataclasses import replace as ReplaceValue

from convert.Geometry.Extrude.Circular.CircularExtrude import BuildCircular
from convert.Geometry.Revolve.SweepVector import OffsetVector
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Container.Container import (
    SldprtArchive,
    SldprtFormatError,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Conics.BuildEllipShell import (
    BuildEllipShell,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Conics.EllipMeasures import (
    EllipMeasures,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Conics.ProveConic import (
    ProveConic,
)
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.geometry.Models.GeometryConics import EllipseGeometry
from interchange.geometry.Models.GeometryCurves import CircleGeometry
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordTopology import TopologyCounts


# a reversed top boss grows along the negative support normal while the sketch centre stays in its own plane
def CircleBody(
    BodyId: str,
    Frame: Transform,
    Profile: CircleGeometry,
    Lower: float,
    Upper: float,
) -> tuple[BrepModel, TopologyCounts, SpaceVector]:
    Model, Volume, AreaValue, Bounds = BuildCircular(
        BodyId, Frame, Profile, Lower, Upper, Profile.radius, Profile.radius
    )
    Centre = OffsetVector(Frame.origin, Frame.x_axis, Profile.center.x)
    Centre = OffsetVector(Centre, Frame.y_axis, Profile.center.y)
    Centre = OffsetVector(Centre, Frame.z_axis, (Lower + Upper) / 2)
    Summary = TopologyCounts(
        solid_count=len(Model.bodies),
        shell_count=len(Model.shells),
        face_count=len(Model.faces),
        edge_count=len(Model.edges),
        vertex_count=len(Model.vertices),
        volume=Volume,
        surface_area=AreaValue,
        bounding_box=Bounds,
        valid=True,
    )
    return Model, Summary, Centre


# only a proven analytic profile can supply the solid and physical measures of its owning extrusion
def BuildConic(Design: CadDocument) -> tuple[BrepModel, TopologyCounts, SpaceVector]:
    (BodyValue,) = Design.bodies
    (Profile,) = Design.sketches
    (Curve,) = Profile.entities
    (Feature,) = Design.feature_timeline
    Definition = Feature.definition
    if type(Definition) is not ExtrudeFeature or Definition.length is None:
        raise ValueError("Missing conic extrusion length")
    Depth = RequireScalar(Definition.length.value)
    Geometry = Curve.geometry
    if type(Geometry) is CircleGeometry:
        Lower, Upper = (-Depth, 0.0) if Definition.reversed else (0.0, Depth)
        return CircleBody(
            BodyValue.id, Design.support_planes[0].transform, Geometry, Lower, Upper
        )
    if type(Geometry) is EllipseGeometry and not Definition.reversed:
        Model = BuildEllipShell(Geometry, Depth, BodyValue.id)
        Centre = SpaceVector(Geometry.center.x, Geometry.center.y, Depth / 2)
        return Model, EllipMeasures(Geometry, Depth, Model), Centre
    raise ValueError("Unsupported generated conic profile")


# failed regeneration must preserve the missing payload refusal on strict reads and omit speculative geometry on partial reads
def ConicSolid(
    Document: CadDocument, Archive: SldprtArchive, Strict: bool
) -> CadDocument:
    try:
        (BodyValue,) = Document.bodies
        Model, Summary, Centre = BuildConic(ProveConic(Document, Archive))
        if Model.validate(frozenset((BodyValue.id,))):
            raise ValueError("Invalid generated conic body")
    except (IndexError, KeyError, ArithmeticError, TypeError, ValueError) as ErrorInfo:
        if Strict:
            raise SldprtFormatError(
                "SLDPRT contains no readable Parasolid payload"
            ) from ErrorInfo
        return Document
    Attributes = FreezeMapping(
        {
            **BodyValue.attributes,
            "solidworks.body_centroid_mm": (Centre.x, Centre.y, Centre.z),
        }
    )
    Bound = ReplaceValue(BodyValue, topology=Summary, attributes=Attributes)
    return ReplaceValue(Document, bodies=(Bound,), brep=Model)
