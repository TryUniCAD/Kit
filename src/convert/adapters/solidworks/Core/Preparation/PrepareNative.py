from pathlib import Path as FilePath, PureWindowsPath

from convert.adapters.base.ContractTypes import KTargetType
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Container.Classic.PartCompression import (
    KClassicMode,
    KClassicOption,
    KQuickMode,
    KQuickOption,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartCandidate import (
    PartCandidate,
)
from convert.adapters.solidworks.Core.Preparation.CheckPartOpts import CheckPartOpts
from convert.adapters.solidworks.Archive.Construction.Sweeps.SweepPart import SweepPart
from convert.adapters.solidworks.Core.Preparation.MakePartRecipe import MakePartRecipe
from convert.adapters.solidworks.Core.Preparation.PlanNative import PlanNative
from convert.adapters.solidworks.Core.Preparation.RunPartPrep import RunPartPrep
from convert.adapters.solidworks.Core.Preparation.ReadPartLabels import ReadPartLabels
from convert.adapters.solidworks.Core.Preparation.Readback.CheckColdRead import (
    CheckColdRead,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ColdReadInput import (
    ColdReadInput,
)
from convert.adapters.solidworks.Core.Preparation.Readback.IsColdRead import IsColdRead
from convert.adapters.solidworks.Core.Preparation.StockCut.StockCandidate import (
    StockCandidate,
)
from interchange.document.Models.DocumentModel import CadDocument


# native part preparation must construct its only recipe from the neutral model target policy and one writer event before output is touched
def PrepareNative(
    DocumentValue: CadDocument,
    TargetValue: KTargetType,
    WrittenAt: int,
    OptionsValue: WriteOptions | None = None,
) -> PartCandidate | StockCandidate | SweepPart:
    SettingsValue = CheckPartOpts(OptionsValue)
    IsReadback = IsColdRead(DocumentValue)
    InputValue = DocumentValue
    if IsReadback:
        FinalValue = SettingsValue.values.get("final_destination", TargetValue)
        if not isinstance(FinalValue, (str, FilePath)):
            raise ValueError(
                "unnamed native streams require an explicit final destination"
            )
        InputValue = ColdReadInput(DocumentValue, PureWindowsPath(FinalValue).stem)
    PlanValue = PlanNative(InputValue)
    Quick = SettingsValue.values.get(KQuickOption) is True
    Previous = KClassicMode.set(SettingsValue.values.get(KClassicOption) is True)
    PriorQuick = KQuickMode.set(Quick)
    try:
        Candidate = RunPartPrep(
            InputValue,
            TargetValue,
            PlanValue,
            MakePartRecipe(ReadPartLabels(PlanValue), WrittenAt),
            SettingsValue,
        )
    finally:
        KQuickMode.reset(PriorQuick)
        KClassicMode.reset(Previous)
    if IsReadback:
        CheckColdRead(DocumentValue, Candidate.BytesValue)
    return Candidate
