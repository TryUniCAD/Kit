from convert.adapters.solidworks.Archive.Construction.Part.Neutral.CheckPartLinks import (
    CheckPartLinks,
)
from convert.adapters.solidworks.Archive.Construction.Styles.ReadStyleText import (
    ReadStyleText,
)
from convert.adapters.solidworks.Core.Preparation.CheckPlainScope import CheckPlainScope
from convert.adapters.solidworks.Core.Preparation.PartCaps import KPartWriteCaps
from interchange.document.Models.DocumentModel import CadDocument
from interchange.document.Validation.DocumentValidate import AssertValid
from interchange.Enums.EnumUnits import UnitSystem
from interchange.Features.PlaneExtAxis import GetExtVector


# projecting the stock alone would hide unsupported cut owners and unrepresented history
def RequirePocket(DocumentValue: CadDocument) -> None:
    CheckPlainScope(DocumentValue)
    AssertValid(DocumentValue)
    if (
        len(DocumentValue.configurations) != 1
        or len(DocumentValue.support_planes) != 1
        or len(DocumentValue.bodies) != 1
        or len(DocumentValue.feature_timeline) != 2
        or len(DocumentValue.sketches) != 2
        or DocumentValue.units != UnitSystem.KMillimeter
        or not DocumentValue.capabilities <= KPartWriteCaps
    ):
        raise ValueError("pocket requires a single millimetre part with two profiles")
    Support = CheckPartLinks(DocumentValue)
    Frame = Support.transform
    for Vector in (Frame.origin, Frame.x_axis, Frame.y_axis, Frame.z_axis):
        _ = GetExtVector(Vector)
    Config = DocumentValue.configurations[0]
    if Support.name != "Front Plane" or Config.active is not True:
        raise ValueError("pocket requires the active configuration and Front Plane")
    Identifiers = (
        Support.id,
        *(Sketch.id for Sketch in DocumentValue.sketches),
        *(Feature.id for Feature in DocumentValue.feature_timeline),
        *(Driver.id for Driver in DocumentValue.parameters),
    )
    if any(
        not ReadStyleText(Identity, "pocket id").strip() for Identity in Identifiers
    ) or len(set(Identifiers)) != len(Identifiers):
        raise ValueError("pocket owner and driver ids must be distinct and nonempty")
    Names = (
        Support.name,
        *(Sketch.name for Sketch in DocumentValue.sketches),
        *(Feature.name for Feature in DocumentValue.feature_timeline),
    )
    Labels = (*Names, Config.name, DocumentValue.metadata.get("name"))
    if any(not ReadStyleText(Label, "pocket label").strip() for Label in Labels) or len(
        set(Names)
    ) != len(Names):
        raise ValueError("pocket requires named owners and distinct feature labels")
    for Index, (Feature, Sketch) in enumerate(
        zip(DocumentValue.feature_timeline, DocumentValue.sketches, strict=True)
    ):
        if (
            Feature.order != Index
            or Feature.OutputBodyIds
            or Feature.suppressed is not False
            or Sketch.suppressed is not False
        ):
            raise ValueError("pocket requires the active boss followed by its cut")
