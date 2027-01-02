from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Construction.Capsules.Neutral.ProjectCapsule import (
    ProjectCapsule,
)
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Capsules.CapsuleBody import (
    CapsuleBody,
)
from convert.Commands.Qualified.Capsules.CapInput import KCapPoints
from convert.Commands.Qualified.Capsules.NativeCapInput import CapCoordinates
from convert.Commands.Qualified.PartDesign import PartDesign
from convert.Commands.Qualified.ProjectPartJson import KPartLocator
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumUnits import UnitSystem
from interchange.geometry.Models.GeometryCurves import ArcGeometry


# undo needs the exact public coordinates and arc parameters before any conversion to metres
def CapPreview(Document: CadDocument) -> CadDocument:
    Locator = Document.metadata.get(KPartLocator)
    if type(Locator) is not str or Document.units != UnitSystem.KMillimeter:
        raise ValueError(
            "Capsule preview requires the original locator and millimetre projection"
        )
    Design = PartDesign(Document, Locator)
    _ = ProjectCapsule(Design)
    (Profile,) = Design.sketches
    (Support,) = Design.support_planes
    (Driver,) = Design.parameters
    (BodyValue,) = Design.bodies
    Right = Profile.entities[1].geometry
    if type(Right) is not ArcGeometry or Driver.value.unit != "mm":
        raise ValueError("Capsule preview requires the right arc and millimetre depth")
    Points = CapCoordinates(Document.metadata.get(KCapPoints))
    Model, Summary, Centre = CapsuleBody(
        BodyValue.id,
        Support.transform,
        tuple((Along / 0.001, Across / 0.001) for Along, Across in Points),
        RequireScalar(Driver.value.value),
        Right.radius,
        Right.start_angle,
    )
    Attributes = FreezeMapping(
        {
            **BodyValue.attributes,
            "solidworks.body_centroid_mm": (Centre.x, Centre.y, Centre.z),
        }
    )
    Result = ReplaceValue(BodyValue, topology=Summary, attributes=Attributes)
    Preview = ReplaceValue(Document, bodies=(Result,), brep=Model)
    Preview.assert_valid()
    return Preview
