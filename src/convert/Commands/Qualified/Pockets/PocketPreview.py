from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.TypedResolved.Geometry.Pockets.PocketBody import (
    PocketBody,
)
from convert.Commands.Qualified.Pockets.PocketInput import CurrentPocket
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.GeometryCurves import CircleGeometry, LineGeometry
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar


# use the edited millimetre lengths directly so a preview does not round them through native metre units
def PocketPreview(Design: CadDocument) -> CadDocument:
    _ = CurrentPocket(Design)
    (Solid,) = Design.bodies
    (Plane,) = Design.support_planes
    Outline, Profile = Design.sketches
    (Contour,) = Outline.closed_profile_entity_ids
    Edges = {
        Entity.id: Entity.geometry
        for Entity in Outline.entities
        if isinstance(Entity.geometry, LineGeometry)
    }
    Points = tuple(
        (Edges[Identity].start.x, Edges[Identity].start.y) for Identity in Contour
    )
    (ToolValue,) = Profile.entities
    Curve = ToolValue.geometry
    if type(Curve) is not CircleGeometry:
        raise ValueError("Pocket preview requires a circular tool")
    Depth = RequireScalar(Design.parameters[0].value.value)
    CutDepth = RequireScalar(Design.parameters[-1].value.value)
    Model, Summary, Centre = PocketBody(
        Solid.id,
        Plane.transform,
        Points,
        Depth,
        (Curve.center.x, Curve.center.y),
        Curve.radius,
        CutDepth,
    )
    Attributes = FreezeMapping(
        {
            **Solid.attributes,
            "solidworks.body_centroid_mm": (Centre.x, Centre.y, Centre.z),
        }
    )
    BodyValue = ReplaceValue(Solid, topology=Summary, attributes=Attributes)
    Preview = ReplaceValue(Design, bodies=(BodyValue,), brep=Model)
    Preview.assert_valid()
    return Preview
