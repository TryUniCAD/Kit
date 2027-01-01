from collections.abc import Mapping
from math import isfinite as IsFinite
from typing import cast as CastValue

from convert.adapters.solidworks.Core.Native import KRefSupportSource
from convert.adapters.solidworks.Core.Preparation.Circle.PlanCircle import PlanCircle
from convert.adapters.solidworks.Core.Preparation.Ellipse.PlanEllipse import PlanEllipse
from convert.adapters.solidworks.Core.Preparation.PartCaps import KPartWriteCaps
from convert.Commands.Qualified.PartDesign import PartDesign
from convert.Commands.Qualified.ProjectPartJson import (
    KPartEpoch,
    KPartLocator,
    KPartSizes,
)
from convert.Commands.Qualified.ReadPartSizes import ReadPartSizes
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.GeometryConics import EllipseGeometry
from interchange.geometry.Models.GeometryCurves import CircleGeometry

# a centre or axis change cannot be reversed using the original driving lengths alone
KOriginalProfile = "solidworks.original_conic"


# the original profile can be reconstructed only when the portable model still names the actual generated owners
def CheckProfile(Document: CadDocument) -> str:
    Document.assert_valid()
    Locator = Document.metadata.get(KPartLocator)
    Recorded = Document.metadata.get(KPartSizes)
    KeySet = {"name", KPartLocator, KPartEpoch, KPartSizes}
    if (
        type(Locator) is not str
        or type(Document.metadata.get(KPartEpoch)) is not int
        or not isinstance(Recorded, Mapping)
        or set(Document.metadata) not in (KeySet, KeySet | {KOriginalProfile})
        or Document.capabilities != KPartWriteCaps
        or len(Document.sketches) != 1
        or len(Document.sketches[0].entities) != 1
        or Document.sketches[0].attributes
        != {"support_plane_source": KRefSupportSource}
    ):
        raise ValueError(
            "Editing requires one generated circle or full ellipse profile"
        )
    Sizes = CastValue(Mapping[str, object], Recorded)
    if set(Sizes) != set(ReadPartSizes(Document)) or any(
        type(Value) is not float or not IsFinite(Value) or Value <= 0
        for Value in Sizes.values()
    ):
        raise ValueError("Profile edit lost the original driving sizes")
    return Locator


# the writer plans validate the complete boss and the relation binding before geometry is allowed to change
def ReadProfile(Document: CadDocument) -> dict[str, float | bool]:
    Locator = CheckProfile(Document)
    Source = PartDesign(Document, Locator)
    Profile = Source.sketches[0]
    Geometry = Profile.entities[0].geometry
    if type(Geometry) is CircleGeometry:
        Circle = PlanCircle(Source)
        Relation = Profile.constraints[0]
        if (
            Circle.IsReversed
            or Circle.PlaneName != "Front Plane"
            or Circle.NameValue != Document.metadata["name"]
            or Relation.parameter_id != Circle.RadialId
            or not Relation.id.endswith(":" + Relation.kind)
        ):
            raise ValueError("Profile edit requires the generated Front Plane circle")
        return {
            "center_x": Geometry.center.x,
            "center_y": Geometry.center.y,
            "diameter": Circle.IsDiameter,
        }
    if type(Geometry) is EllipseGeometry:
        Ellipse = PlanEllipse(Source)
        if Ellipse.NameValue != Document.metadata["name"]:
            raise ValueError("Profile edit requires the generated ellipse name")
        return {
            "center_x": Geometry.center.x,
            "center_y": Geometry.center.y,
            "axis_x": Geometry.major_axis.x,
            "axis_y": Geometry.major_axis.y,
            "major_radius": Geometry.major_radius,
            "minor_radius": Geometry.minor_radius,
        }
    raise ValueError("Profile edit requires a generated circle or full ellipse")
