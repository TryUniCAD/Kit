from dataclasses import replace as ReplaceValue
from pathlib import PureWindowsPath

from convert.adapters.base.ContractTypes import KTargetType
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Archive.Construction.Part.CheckPartInput import (
    CheckPartInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Construction.Revolves.Neutral.ProjectRevolve import (
    ProjectRevolve,
)
from convert.adapters.solidworks.Core.Preparation.FinalPartPath import FinalPartPath
from convert.adapters.solidworks.Core.Preparation.MakePartRecipe import MakePartRecipe
from interchange.document.Models.DocumentModel import CadDocument


# preparation must bind the actual neutral configuration and final self pathname before any archive graph can be built
def RevPrepInput(
    DocumentValue: CadDocument,
    TargetValue: KTargetType,
    WrittenAt: int,
    SettingsValue: WriteOptions,
) -> PartBuildInput:
    PlanValue = ProjectRevolve(DocumentValue)
    ConfigValue = DocumentValue.configurations[0]
    if SettingsValue.configuration not in (None, ConfigValue.id, ConfigValue.name):
        raise ValueError("requested revolve write configuration is unavailable")
    RecipeValue = MakePartRecipe(PlanValue, WrittenAt)
    OutputValue = FinalPartPath(
        TargetValue, SettingsValue, RecipeValue.OutputValue, PlanValue.NameValue
    )
    if PureWindowsPath(OutputValue.PathName).stem != PlanValue.NameValue:
        raise ValueError("revolve self path must preserve the exact part name")
    InputValue = ReplaceValue(RecipeValue, OutputValue=OutputValue)
    CheckPartInput(DocumentValue, InputValue, PlanValue)
    return InputValue
