from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.Hole.Analytic.HoleHistory import (
    HoleHistory,
    HoleSelections,
)
from convert.adapters.solidworks.Core.Hole.Analytic.HoleProfiles import HoleProfiles
from convert.adapters.solidworks.Core.Hole.Analytic.SimpleHoleSpec import (
    CheckSimpleHole,
    HoleSource,
    SimpleHoleSpec as SimpleHoleSpec,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Pockets.HoleBody import (
    HoleBody,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureBody import DesignBody
from interchange.geometry.Models.SupportPlane import SupportPlane
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordConfig import Configuration


# a plane at the end of the seed carries the owned profile and retains its explicit face attachment
def HoleDesign(Sizes: SimpleHoleSpec) -> CadDocument:
    Outline, Profile, Drivers = HoleProfiles(Sizes)
    (Diameter,) = (Driver for Driver in Drivers if Driver.id == "hole:diameter")
    First, Second, Limits = HoleHistory(Sizes, Diameter)
    Support, Scope = HoleSelections(Sizes)
    Upper = Transform(SpaceVector(0.0, 0.0, Sizes.Thickness))
    return CadDocument(
        HoleSource(Sizes),
        (Configuration("config:default", "Default", active=True),),
        (*Drivers, *Limits),
        (
            SupportPlane("seed:plane", "Front Plane", Transform()),
            SupportPlane(
                "hole:plane", "Top face", Upper, support_selection_id=Support.id
            ),
        ),
        (Outline, Profile),
        (Support, Scope),
        (First, Second),
        (DesignBody("seed:body", "SeedBody", Second.id),),
        metadata=FreezeMapping({"name": "SimpleHole"}),
    )


# the generated volume and centroid belong to the remaining material beneath and around the selected opening
def WithHoleSolid(Design: CadDocument, Sizes: SimpleHoleSpec) -> CadDocument:
    (Result,) = Design.bodies
    Shape, Counts, Centroid = HoleBody(
        Result.id,
        Sizes.Width,
        Sizes.Height,
        Sizes.Thickness,
        (Sizes.CenterX, Sizes.CenterY),
        Sizes.Diameter,
        Sizes.BlindDepth,
    )
    if Shape.validate(frozenset((Result.id,))):
        raise ValueError("invalid upper face hole topology")
    Properties = FreezeMapping(
        {"solidworks.body_centroid_mm": (Centroid.x, Centroid.y, Centroid.z)}
    )
    Final = ReplaceValue(Result, topology=Counts, attributes=Properties)
    return ReplaceValue(Design, bodies=(Final,), brep=Shape)


# a design without solved geometry must keep the same owners and termination as the full solid preview
def PreviewHole(Sizes: SimpleHoleSpec, *, IncludeBrep: bool = True) -> CadDocument:
    if type(Sizes) is not SimpleHoleSpec or type(IncludeBrep) is not bool:
        raise ValueError(
            "a simple hole specification and an explicit boolean are required"
        )
    Checked = CheckSimpleHole(Sizes)
    Design = HoleDesign(Checked)
    Projected = WithHoleSolid(Design, Checked) if IncludeBrep else Design
    Projected.assert_valid()
    return Projected
