from re import fullmatch as FullMatch

from convert.adapters.solidworks.Archive.Construction.Part.Neutral.RequirePlainDoc import (
    RequirePlainDoc,
)
from convert.adapters.solidworks.Core.Preparation.CheckPlainScope import CheckPlainScope
from convert.adapters.solidworks.Core.Preparation.PartCaps import KPartWriteCaps
from interchange.document.Models.DocumentModel import CadDocument


# an authored ring cannot stand in for recovered source history or any unresolved model state
def CheckRingDoc(DocumentValue: CadDocument) -> None:
    CheckPlainScope(DocumentValue)
    RequirePlainDoc(DocumentValue, ParameterCount=3)
    Source = DocumentValue.source
    Config = DocumentValue.configurations[0]
    Profile = DocumentValue.sketches[0]
    if (
        Source.format_id != "kit-neutral"
        or Source.container_version != ""
        or Source.application_version != ""
        or not Source.path.strip()
        or "\x00" in Source.path
        or not FullMatch("[0-9a-fA-F]{64}", Source.sha256)
        or not DocumentValue.capabilities <= KPartWriteCaps
        or DocumentValue.units != "mm"
        or Config.name != "Default"
        or Config.active is not True
        or DocumentValue.support_planes[0].name != "Front Plane"
        or Profile.suppressed is not False
        or Profile.attributes
    ):
        raise ValueError(
            "the ring requires an authored millimetre part and one active Front sketch"
        )
    if len(Profile.entities) != 3 or len(Profile.constraints) != 3:
        raise ValueError("the ring requires one fixed point and two driven circles")
    if len(Profile.parameter_ids) != 2 or len(set(Profile.parameter_ids)) != 2:
        raise ValueError("the ring requires two separate sketch parameters")
