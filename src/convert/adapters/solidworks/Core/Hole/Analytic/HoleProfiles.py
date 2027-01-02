from convert.adapters.solidworks.Core.Hole.Analytic.HoleSeed import HoleSeed
from convert.adapters.solidworks.Core.Hole.Analytic.SimpleHoleSpec import SimpleHoleSpec
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.Enums.EnumValues import ValueKind
from interchange.geometry.Models.GeometryCurves import CircleGeometry, PointGeometry
from interchange.geometry.Models.Sketch import (
    ConstraintRef,
    Sketch,
    SketchEntity,
    SketchRelation,
)
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.Records.RecordParameter import Parameter, ParameterValue


# the owning sketch distinguishes each driving length from the extrusion and cutting depths
def HoleDriver(Identity: str, Label: str, Length: float, Owner: str) -> Parameter:
    return Parameter(
        Identity, Label, ParameterValue(Length, ValueKind.KLength, "mm"), owner_id=Owner
    )


# a fixed local origin keeps both position dimensions independent of the diameter on the upper face
def HoleProfiles(Sizes: SimpleHoleSpec) -> tuple[Sketch, Sketch, tuple[Parameter, ...]]:
    Width = HoleDriver("seed:width", "Width", Sizes.Width, "seed:profile")
    Height = HoleDriver("seed:height", "Height", Sizes.Height, "seed:profile")
    Stock = HoleSeed(Sizes, Width.id, Height.id)
    SketchId = "hole:profile"
    CenterX = HoleDriver("hole:x", "CenterX", Sizes.CenterX, SketchId)
    CenterY = HoleDriver("hole:y", "CenterY", Sizes.CenterY, SketchId)
    Diameter = HoleDriver("hole:diameter", "Diameter", Sizes.Diameter, SketchId)
    Origin = SketchEntity(
        "hole:origin",
        GeometryKind.KPoint,
        PointGeometry(PlaneVector(0.0, 0.0)),
        construction=True,
        fixed=True,
    )
    Center = PlaneVector(Sizes.CenterX, Sizes.CenterY)
    Circle = SketchEntity(
        "hole:circle",
        GeometryKind.KCircle,
        CircleGeometry(Center, Sizes.Diameter / 2.0),
    )
    Offsets = (ConstraintRef(Origin.id), ConstraintRef(Circle.id, "center"))
    Rules = (
        SketchRelation("hole:anchor", "fixed", (ConstraintRef(Origin.id),)),
        SketchRelation("hole:horizontal", "distance_x", Offsets, CenterX.id),
        SketchRelation("hole:vertical", "distance_y", Offsets, CenterY.id),
        SketchRelation(
            "hole:size", "diameter", (ConstraintRef(Circle.id),), Diameter.id
        ),
    )
    Profile = Sketch(
        SketchId,
        "RecipeProfile",
        "hole:plane",
        (Circle, Origin),
        Rules,
        (CenterX.id, CenterY.id, Diameter.id),
        ((Circle.id,),),
    )
    return Stock, Profile, (Width, Height, CenterX, CenterY, Diameter)
