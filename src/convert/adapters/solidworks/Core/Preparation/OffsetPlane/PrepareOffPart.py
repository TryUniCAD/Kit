from dataclasses import replace as ReplaceValue
from pathlib import PureWindowsPath

from convert.adapters.base.ContractTypes import KTargetType
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Archive.Construction.OffsetPlane.MakeOffPart import (
    MakeOffPart,
)
from convert.adapters.solidworks.Archive.Construction.Part.CheckPartInput import (
    CheckPartInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartCandidate import (
    PartCandidate,
)
from convert.adapters.solidworks.Container.Classic.PartCompression import (
    KClassicMode,
    KClassicOption,
    KQuickMode,
    KQuickOption,
)
from convert.adapters.solidworks.Core.Preparation.CheckPartOpts import CheckPartOpts
from convert.adapters.solidworks.Core.Preparation.FinalPartPath import FinalPartPath
from convert.adapters.solidworks.Core.Preparation.MakePartRecipe import MakePartRecipe
from convert.adapters.solidworks.Core.Preparation.OffsetPlane.PlanOffPart import (
    PlanOffPart,
)
from interchange.document.Models.DocumentModel import CadDocument


# the document origin must stay on the selected principal plane while the sketch follows the translated datum
def PrepareOffPart(
    DocumentValue: CadDocument,
    TargetValue: KTargetType,
    WrittenAt: int,
    OptionsValue: WriteOptions | None = None,
) -> PartCandidate:
    SettingsValue = CheckPartOpts(OptionsValue)
    PlanValue, DatumValue = PlanOffPart(DocumentValue)
    ConfigValue = DocumentValue.configurations[0]
    if SettingsValue.configuration not in (None, ConfigValue.id, ConfigValue.name):
        raise ValueError("requested offset write configuration is unavailable")
    RecipeValue = MakePartRecipe(PlanValue, WrittenAt)
    OutputValue = FinalPartPath(
        TargetValue, SettingsValue, RecipeValue.OutputValue, PlanValue.NameValue
    )
    if PureWindowsPath(OutputValue.PathName).stem != PlanValue.NameValue:
        raise ValueError("offset output must retain the exact modeled basename")
    InputValue = ReplaceValue(
        RecipeValue,
        OutputValue=OutputValue,
        SystemValue=ReplaceValue(
            RecipeValue.SystemValue, OriginAxis=PlanValue.AxisValue
        ),
    )
    CheckPartInput(
        DocumentValue,
        InputValue,
        PlanValue,
        (DatumValue.NameValue,),
        OriginAxis=PlanValue.AxisValue,
    )
    Previous = KClassicMode.set(SettingsValue.values.get(KClassicOption) is True)
    PriorQuick = KQuickMode.set(SettingsValue.values.get(KQuickOption) is True)
    try:
        return MakeOffPart(PlanValue, DatumValue, InputValue)
    finally:
        KQuickMode.reset(PriorQuick)
        KClassicMode.reset(Previous)
