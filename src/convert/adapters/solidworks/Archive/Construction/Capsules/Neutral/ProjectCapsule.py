from convert.adapters.solidworks.Archive.Construction.Capsules.Neutral.CapsulePlan import (
    CapsulePlan,
)
from convert.adapters.solidworks.Archive.Construction.Capsules.Neutral.ReadCapsule import (
    ReadCapsule,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.CheckPlainLinks import (
    CheckPlainLinks,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadLength import (
    ReadLength,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadPrincAxis import (
    ReadPrincAxis,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.RequireBossDef import (
    RequireBossDef,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.RequirePlainDoc import (
    RequirePlainDoc,
)
from convert.adapters.solidworks.Archive.Construction.Styles.ReadStyleText import (
    ReadStyleText,
)
from convert.adapters.solidworks.Core.Preparation.CheckPlainScope import CheckPlainScope
from convert.adapters.solidworks.Core.Preparation.PartCaps import KPartWriteCaps
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumUnits import UnitSystem
from interchange.Features.PlaneExtAxis import GetExtVector


# the mixed profile supplies geometry alone so its only driving dimension must belong to the forward blind boss
def ProjectCapsule(DocumentValue: CadDocument) -> CapsulePlan:
    CheckPlainScope(DocumentValue)
    RequirePlainDoc(DocumentValue)
    (Support,) = DocumentValue.support_planes
    (Profile,) = DocumentValue.sketches
    (Creator,) = DocumentValue.feature_timeline
    (Driver,) = DocumentValue.parameters
    (Config,) = DocumentValue.configurations
    Frame = Support.transform
    AxisValue = ReadPrincAxis(Frame)
    for Vector in (Frame.origin, Frame.x_axis, Frame.y_axis, Frame.z_axis):
        _ = GetExtVector(Vector)
    Definition = RequireBossDef(Creator, AxisValue)
    if Definition.direction is not None:
        _ = GetExtVector(Definition.direction)
    CheckPlainLinks(DocumentValue, Definition, AxisValue=AxisValue)
    Length = Definition.length
    if (
        DocumentValue.units not in (UnitSystem.KMeter, UnitSystem.KMillimeter)
        or not DocumentValue.capabilities <= KPartWriteCaps
        or (AxisValue, Support.name) not in (("z", "Front Plane"), ("y", "Top Plane"))
        or Definition.reversed
        or Definition.symmetric is not False
        or Creator.suppressed is not False
        or Config.active is not True
        or Creator.OutputBodyIds
        or Length is None
        or Length.unit not in ("m", "mm")
    ):
        raise ValueError(
            "capsule requires a metric forward blind boss on the Front or Top Plane"
        )
    DepthValue = ReadLength(Length)
    if ReadLength(Driver.value) != DepthValue:
        raise ValueError("capsule depth must agree with the driving parameter")
    NameValue = ReadStyleText(DocumentValue.metadata.get("name"), "capsule name")
    Names = (NameValue, Config.name, Support.name, Profile.name, Creator.name)
    if (
        any(not ReadStyleText(Label, "capsule label").strip() for Label in Names)
        or len(set(Names[2:])) != 3
    ):
        raise ValueError("capsule requires explicit names and distinct feature labels")
    ScaleValue = 1.0 if DocumentValue.units == UnitSystem.KMeter else 0.001
    return CapsulePlan(
        NameValue,
        Config.name,
        Support.name,
        Profile.name,
        Creator.name,
        DepthValue,
        ReadCapsule(Profile, ScaleValue),
        AxisValue,
    )
