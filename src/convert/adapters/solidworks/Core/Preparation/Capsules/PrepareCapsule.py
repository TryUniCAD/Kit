from dataclasses import replace as ReplaceValue
from pathlib import PureWindowsPath

from convert.adapters.base.ContractTypes import KTargetType
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Archive.Construction.Capsules.MakeCapPart import (
    MakeCapPart,
)
from convert.adapters.solidworks.Archive.Construction.Capsules.Neutral.ProjectCapsule import (
    ProjectCapsule,
)
from convert.adapters.solidworks.Archive.Construction.Part.CheckPartInput import (
    CheckPartInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartCandidate import (
    PartCandidate,
)
from convert.adapters.solidworks.Archive.Construction.Units.UnitInput import UnitInput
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


# the mixed profile must use the chosen support and its actual document units while retaining the ordinary self locator
def PrepareCapsule(
    DocumentValue: CadDocument,
    TargetValue: KTargetType,
    WrittenAt: int,
    OptionsValue: WriteOptions | None = None,
) -> PartCandidate:
    Settings = CheckPartOpts(OptionsValue)
    PlanValue = ProjectCapsule(DocumentValue)
    Config = DocumentValue.configurations[0]
    if Settings.configuration not in (None, Config.id, Config.name):
        raise ValueError("requested capsule write configuration is unavailable")
    Recipe = MakePartRecipe(PlanValue, WrittenAt)
    Output = FinalPartPath(
        TargetValue, Settings, Recipe.OutputValue, PlanValue.NameValue
    )
    if PureWindowsPath(Output.PathName).stem != PlanValue.NameValue:
        raise ValueError("capsule output must retain the exact modeled basename")
    Units = Recipe.DocumentUnits
    if DocumentValue.units == "m":
        Units = UnitInput("m", Units.AngleUnit, "mks", Units.DecimalPlaces)
    InputValue = ReplaceValue(
        Recipe,
        DocumentUnits=Units,
        OutputValue=Output,
        SystemValue=ReplaceValue(Recipe.SystemValue, OriginAxis=PlanValue.AxisValue),
    )
    CheckPartInput(DocumentValue, InputValue, PlanValue, OriginAxis=PlanValue.AxisValue)
    Previous = KClassicMode.set(Settings.values.get(KClassicOption) is True)
    PriorQuick = KQuickMode.set(Settings.values.get(KQuickOption) is True)
    try:
        return MakeCapPart(PlanValue, InputValue)
    finally:
        KQuickMode.reset(PriorQuick)
        KClassicMode.reset(Previous)
