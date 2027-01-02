from convert.adapters.solidworks.Core.Hole.Analytic.SimpleHoleSpec import SimpleHoleSpec
from interchange.Core.Common import FreezeMapping
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Enums.EnumValues import ValueKind
from interchange.Features.FeatureExtrude import ExtrudeEnd, ExtrudeFeature
from interchange.Features.FeatureKinds import HoleFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.Selection import Selection, SelectPathElem
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordParameter import Parameter, ParameterValue


# the face pick determines placement while the separate body pick limits the affected solid
def HoleSelections(Sizes: SimpleHoleSpec) -> tuple[Selection, Selection]:
    Support = Selection(
        "hole:support",
        "Upper end face",
        (SelectPathElem("feature", "seed:feature", "end_face"),),
        query=FreezeMapping({"role": "hole_support", "normal": (0.0, 0.0, 1.0)}),
        point=SpaceVector(Sizes.CenterX, Sizes.CenterY, Sizes.Thickness),
    )
    Scope = Selection(
        "hole:scope",
        "Seed body",
        (SelectPathElem("feature", "seed:feature", "body"),),
        query=FreezeMapping({"role": "hole_scope"}),
    )
    return Support, Scope


# through holes keep an inactive zero depth while the stock determines the removed length
def HoleHistory(
    Sizes: SimpleHoleSpec, Diameter: Parameter
) -> tuple[FeatureStep, FeatureStep, tuple[Parameter, ...]]:
    Height = ParameterValue(Sizes.Thickness, ValueKind.KLength, "mm")
    Stock = Parameter("seed:thickness", "Thickness", Height, owner_id="seed:feature")
    First = FeatureStep(
        Stock.owner_id,
        "SeedFeature",
        FeatureKind.KExtrusion,
        0,
        sketch_id="seed:profile",
        parameter_ids=(Stock.id,),
        operation=BooleanOp.KCreate,
        definition=ExtrudeFeature(Height),
    )
    Drivers = [Stock]
    CutIds: tuple[str, ...] = ()
    if Sizes.BlindDepth is None:
        Depth = ParameterValue(0.0, ValueKind.KLength, "mm")
        EndValue = ExtrudeEnd.KThroughAll
    else:
        Depth = ParameterValue(Sizes.BlindDepth, ValueKind.KLength, "mm")
        Blind = Parameter("hole:depth", "BlindDepth", Depth, owner_id="hole:feature")
        Drivers.append(Blind)
        CutIds = (Blind.id,)
        EndValue = ExtrudeEnd.KBlind
    Second = FeatureStep(
        "hole:feature",
        "SketchHole",
        FeatureKind.KHole,
        1,
        input_feature_ids=(First.id,),
        sketch_id="hole:profile",
        parameter_ids=CutIds,
        operation=BooleanOp.KCutOperation,
        definition=HoleFeature(Diameter.value, Depth, EndValue),
        selection_ids=("hole:support", "hole:scope"),
        attributes=FreezeMapping(
            {"direction": (0.0, 0.0, -1.0), "diameter_parameter_id": Diameter.id}
        ),
    )
    return First, Second, tuple(Drivers)
