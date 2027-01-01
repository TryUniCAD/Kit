from convert.adapters.base.ContractTypes import KTargetType
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Archive.Construction.Revolves.Part.MakeRevPart import (
    MakeRevPart,
)
from convert.adapters.solidworks.Archive.Construction.Revolves.Part.RevolvePart import (
    RevolvePart,
)
from convert.adapters.solidworks.Container.Classic.PartCompression import (
    KClassicMode,
    KClassicOption,
    KQuickMode,
    KQuickOption,
)
from convert.adapters.solidworks.Core.Preparation.CheckPartOpts import CheckPartOpts
from convert.adapters.solidworks.Core.Preparation.Revolve.RevPrepInput import (
    RevPrepInput,
)
from interchange.document.Models.DocumentModel import CadDocument


# a scoped internal entry must construct a complete native revolve from the current document and explicit writer event without public registration
def PrepareRevolve(
    DocumentValue: CadDocument,
    TargetValue: KTargetType,
    WrittenAt: int,
    OptionsValue: WriteOptions | None = None,
) -> RevolvePart:
    SettingsValue = CheckPartOpts(OptionsValue)
    InputValue = RevPrepInput(DocumentValue, TargetValue, WrittenAt, SettingsValue)
    Previous = KClassicMode.set(SettingsValue.values.get(KClassicOption) is True)
    PriorQuick = KQuickMode.set(SettingsValue.values.get(KQuickOption) is True)
    try:
        return MakeRevPart(DocumentValue, InputValue)
    finally:
        KQuickMode.reset(PriorQuick)
        KClassicMode.reset(Previous)
