from dataclasses import replace as ReplaceValue
from pathlib import PureWindowsPath

from convert.adapters.base.ContractTypes import KTargetType
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Archive.Construction.Part.CheckPartInput import (
    CheckPartInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.EmitPartArchive import (
    EmitPartArchive,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Construction.ThroughAll.ThroughStock import (
    ThroughStock,
)
from convert.adapters.solidworks.Archive.Definition.Construction.MakePartDef import (
    MakePartDef,
)
from convert.adapters.solidworks.Container.Container import BuildSldprt
from convert.adapters.solidworks.Core.Preparation.CheckPartOpts import CheckPartOpts
from convert.adapters.solidworks.Core.Preparation.FinalPartPath import FinalPartPath
from convert.adapters.solidworks.Core.Preparation.Joined.MakeJoinGraph import (
    MakeJoinGraph,
)
from convert.adapters.solidworks.Core.Preparation.Joined.MakeJoinHeaders import (
    MakeJoinHeaders,
)
from convert.adapters.solidworks.Core.Preparation.Joined.PlanJoined import PlanJoined
from convert.adapters.solidworks.Core.Preparation.MakePartRecipe import MakePartRecipe
from convert.adapters.solidworks.Core.Preparation.StockCut.StockCandidate import (
    StockCandidate,
)
from convert.adapters.solidworks.Core.Preparation.StockCut.StockKeywords import (
    BossKeywords,
)
from interchange.document.Models.DocumentModel import CadDocument


# an internal joined candidate must keep the original configuration and model identity without publishing to the target
def PrepareJoined(
    DocumentValue: CadDocument,
    SinkValue: KTargetType,
    WrittenAt: int,
    Options: WriteOptions | None = None,
) -> StockCandidate:
    Settings = CheckPartOpts(Options)
    Plate, Raised = PlanJoined(DocumentValue)
    Inputs = JoinedInputs(DocumentValue, SinkValue, WrittenAt, Settings, Plate, Raised)
    Graph = MakeJoinGraph(Inputs, Plate, Raised)
    Streams, _, _ = EmitPartArchive(
        Graph.SystemValue,
        Graph.RootValues,
        MakeJoinHeaders(Graph, Inputs),
        MakePartDef(Inputs.DefinitionValue, Inputs.DensityValue),
        Inputs,
        BossKeywords(Graph.SystemValue, Graph.BossValues, Inputs, Plate.NameValue),
    )
    return StockCandidate(Streams, BuildSldprt(Streams, FormatVersion=4))


# following reference features must share the same target path configuration and complete name checks
def JoinedInputs(
    DocumentValue: CadDocument,
    SinkValue: KTargetType,
    WrittenAt: int,
    Settings: WriteOptions,
    Plate: ThroughStock,
    Raised: ThroughStock,
    *Following: str,
) -> PartBuildInput:
    (Config,) = DocumentValue.configurations
    if Settings.configuration not in (None, Config.id, Config.name):
        raise ValueError("requested joined configuration is unavailable")
    Recipe = MakePartRecipe(Plate, WrittenAt)
    Output = FinalPartPath(SinkValue, Settings, Recipe.OutputValue, Plate.NameValue)
    if PureWindowsPath(Output.PathName).stem != Plate.NameValue:
        raise ValueError("joined destination must preserve the modeled basename")
    Inputs = ReplaceValue(Recipe, OutputValue=Output)
    CheckPartInput(
        DocumentValue,
        Inputs,
        Plate,
        (Raised.SketchName, Raised.FeatureName, *Following),
    )
    return Inputs
