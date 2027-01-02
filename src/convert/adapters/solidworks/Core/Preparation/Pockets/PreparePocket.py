from dataclasses import replace as ReplaceValue
from pathlib import PureWindowsPath

from convert.adapters.base.ContractTypes import KTargetType
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Archive.Construction.Part.MakeBlindPart import (
    MakeBlindByPlan,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartCandidate import (
    PartCandidate,
)
from convert.adapters.solidworks.Archive.Construction.Pockets.Neutral.ProjectPocket import (
    ProjectPocket,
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
from interchange.document.Models.DocumentModel import CadDocument


# the blind pocket must retain both sketches in the same authored configuration without publishing an unmeasured file
def PreparePocket(
    DocumentValue: CadDocument,
    TargetValue: KTargetType,
    WrittenAt: int,
    OptionsValue: WriteOptions | None = None,
) -> PartCandidate:
    Settings = CheckPartOpts(OptionsValue)
    Pocket = ProjectPocket(DocumentValue)
    PlanValue = Pocket.BossValue
    (Config,) = DocumentValue.configurations
    if Settings.configuration not in (None, Config.id, Config.name):
        raise ValueError("requested pocket configuration is unavailable")
    Recipe = MakePartRecipe(PlanValue, WrittenAt)
    Output = FinalPartPath(
        TargetValue, Settings, Recipe.OutputValue, PlanValue.NameValue
    )
    if PureWindowsPath(Output.PathName).stem != PlanValue.NameValue:
        raise ValueError("pocket output must retain the exact modeled basename")
    Inputs = ReplaceValue(Recipe, OutputValue=Output)
    Previous = KClassicMode.set(Settings.values.get(KClassicOption) is True)
    PriorQuick = KQuickMode.set(Settings.values.get(KQuickOption) is True)
    try:
        return MakeBlindByPlan(DocumentValue, Inputs, PlanValue, PocketValue=Pocket)
    finally:
        KQuickMode.reset(PriorQuick)
        KClassicMode.reset(Previous)
