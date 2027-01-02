from dataclasses import replace as ReplaceValue
from pathlib import PureWindowsPath

from convert.adapters.base.ContractTypes import KTargetType
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Archive.Construction.Blind.BlindEndInput import (
    BlindEndInput,
)
from convert.adapters.solidworks.Archive.Construction.Configuration.SetCfgStampMut import (
    SetCfgStampMut,
)
from convert.adapters.solidworks.Archive.Construction.Extrusion.MakeBlindMut import (
    MakeBlindMut,
)
from convert.adapters.solidworks.Archive.Construction.Nodes.PersistentIds import (
    PersistentIds,
)
from convert.adapters.solidworks.Archive.Construction.PairedRadii.MakeRingPairMut import (
    MakeRingSetMut,
)
from convert.adapters.solidworks.Archive.Construction.PairedRadii.RadiusLabel import (
    RadiusLabel,
)
from convert.adapters.solidworks.Archive.Construction.Part.CheckPartInput import (
    CheckPartInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.EmitPartArchive import (
    EmitPartArchive,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakePartBaseMut import (
    MakePartBaseMut,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakePartHeaders import (
    MakePartHeaders,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakePartKeys import (
    MakePartKeys,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Construction.SketchDimensions.MakeSketchKeys import (
    MakeSketchKeys,
)
from convert.adapters.solidworks.Archive.Definition.Construction.MakePartDef import (
    MakePartDef,
)
from convert.adapters.solidworks.Container.Container import BuildSldprt
from convert.adapters.solidworks.Core.Preparation.CheckPartOpts import CheckPartOpts
from convert.adapters.solidworks.Core.Preparation.FinalPartPath import FinalPartPath
from convert.adapters.solidworks.Core.Preparation.MakePartRecipe import MakePartRecipe
from convert.adapters.solidworks.Core.Preparation.Ring.PlanRing import PlanRing
from convert.adapters.solidworks.Core.Preparation.Ring.RingPlan import RingPlan
from convert.adapters.solidworks.Core.Preparation.StockCut.StockCandidate import (
    StockCandidate,
)
from interchange.document.Models.DocumentModel import CadDocument


# place the two fresh leaders on opposite sides of the common centre in the local sketch frame
def RingLabels(PlanValue: RingPlan, Leader: int) -> tuple[RadiusLabel, RadiusLabel]:
    CenterX, CenterY = PlanValue.OuterValue.CenterValue
    Outer = PlanValue.OuterValue.RadiusValue
    Inner = PlanValue.InnerValue.RadiusValue
    return (
        RadiusLabel(
            PlanValue.OuterName, (CenterX + 2 * Outer, CenterY + Outer), Leader
        ),
        RadiusLabel(
            PlanValue.InnerName, (CenterX - 2 * Inner, CenterY - Inner), Leader
        ),
    )


# a first boss consumes one actual sketch root while its keyword list retains both live driving radii
def BuildRing(PlanValue: RingPlan, Inputs: PartBuildInput) -> StockCandidate:
    Allocator = PersistentIds()
    System = MakePartBaseMut(Inputs, PlanValue, Allocator)
    Profiles, Dimensions = MakeRingSetMut(
        PlanValue.SketchName,
        System.RootValue,
        System.SystemValues.PlaneValues[PlanValue.AxisValue],
        PlanValue.OuterValue,
        PlanValue.InnerValue,
        RingLabels(PlanValue, Inputs.SelectedLeader),
        Inputs.TargetValue,
        Allocator,
        DesignIntent=Inputs.DesignIntent,
    )
    BossValue = MakeBlindMut(
        PlanValue.FeatureName,
        System.RootValue,
        Profiles[0],
        BlindEndInput(PlanValue.DepthValue, False, 19000),
        Inputs.TargetValue,
        Allocator,
        Inputs.DesignIntent,
        Inputs.SelectedLeader,
    )
    SetCfgStampMut(System.ConfigValues[0], Allocator)
    Roots = (*System.FeatureValues, Profiles[0].ProfileValue, BossValue.FeatureValue)
    SketchKeys = MakeSketchKeys(Dimensions, Inputs.DocumentUnits.LengthUnit)
    Streams, _, _ = EmitPartArchive(
        System,
        Roots,
        MakePartHeaders(System, Inputs, Allocator),
        MakePartDef(Inputs.DefinitionValue, Inputs.DensityValue),
        Inputs,
        MakePartKeys(System, Roots, Inputs, PlanValue, SketchKeys),
    )
    return StockCandidate(Streams, BuildSldprt(Streams, FormatVersion=4))


# the enabled merge request belongs to the end specification even when the extrusion creates the first solid
def PrepareRing(
    DocumentValue: CadDocument,
    SinkValue: KTargetType,
    WrittenAt: int,
    Options: WriteOptions | None = None,
    *,
    MergeRequest: bool,
) -> StockCandidate:
    if MergeRequest is not True:
        raise ValueError("the fresh ring requires an explicit enabled Merge request")
    Settings = CheckPartOpts(Options)
    PlanValue = PlanRing(DocumentValue)
    (Config,) = DocumentValue.configurations
    if Settings.configuration not in (None, Config.id, Config.name):
        raise ValueError("requested ring configuration is unavailable")
    Recipe = MakePartRecipe(PlanValue, WrittenAt)
    Output = FinalPartPath(SinkValue, Settings, Recipe.OutputValue, PlanValue.NameValue)
    if PureWindowsPath(Output.PathName).stem != PlanValue.NameValue:
        raise ValueError("ring destination must preserve the modeled basename")
    Inputs = ReplaceValue(Recipe, OutputValue=Output)
    CheckPartInput(DocumentValue, Inputs, PlanValue)
    return BuildRing(PlanValue, Inputs)
