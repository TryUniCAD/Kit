from pathlib import PureWindowsPath
from typing import TypeAlias

from convert.adapters.solidworks.Archive.Construction.Chamfers.ChmfPlan import ChmfPlan
from convert.adapters.solidworks.Archive.Construction.Chamfers.MakeChmfPart import (
    MakeChmfPart,
)
from convert.adapters.solidworks.Archive.Construction.Ellipse.EllipsePlan import (
    EllipsePlan,
)
from convert.adapters.solidworks.Archive.Construction.Model.GraphValue import FieldInt
from convert.adapters.solidworks.Archive.Construction.Part.Equations.SizedPlan import (
    SizedPlan,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakePlannedPart import (
    MakePlannedPart,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.CirclePlan import (
    CirclePlan,
)
from convert.adapters.solidworks.Archive.Construction.Shells.MakeShellPart import (
    MakeShellPart,
)
from convert.adapters.solidworks.Archive.Construction.Shells.OpenShellPlan import (
    OpenShellPlan,
)
from convert.adapters.solidworks.Archive.Header.HeaderFields import KHeaderVersion
from convert.adapters.solidworks.Archive.Header.ReadFileTable import GetFileRef
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeaderGraph
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Container.Archive import ContainerMo
from convert.adapters.solidworks.Container.Container import (
    KDefaultFileId,
    SldprtArchive,
)
from convert.adapters.solidworks.Core.Preparation.BindPartIntent import BindPartIntent
from convert.adapters.solidworks.Core.Preparation.MakePartRecipe import MakePartRecipe
from convert.adapters.solidworks.Core.Preparation.PlanNative import PlanNative
from convert.adapters.solidworks.Core.Preparation.ReadPartLabels import ReadPartLabels
from convert.adapters.solidworks.Core.Preparation.Readback.ColdReadInput import (
    ColdReadInput,
)
from convert.adapters.solidworks.Core.Preparation.RequirePartPath import RequirePartPath
from convert.adapters.solidworks.Core.Preparation.StockCut.MakeStockPart import (
    MakeStockPart,
)
from convert.adapters.solidworks.Core.Preparation.StockCut.TwoStockPlan import (
    TwoStockPlan,
)
from convert.adapters.solidworks.Core.Preparation.Sweeps.SweepIntent import SweepIntent
from convert.adapters.solidworks.Core.TypedResolved.Geometry.SweepSolid import (
    ProveSweep,
)
from interchange.document.Models.DocumentModel import CadDocument

# only profiles whose solid builders consume every geometric choice may leave regeneration
KBossPlan: TypeAlias = (
    CirclePlan
    | EllipsePlan
    | SizedPlan
    | ChmfPlan
    | SweepIntent
    | TwoStockPlan
    | OpenShellPlan
)


# the typed self reference supplies both save time and name without resolving any external path
def BossIdentity(Archive: SldprtArchive) -> tuple[str, int]:
    if (
        Archive.format_version != 4
        or Archive.file_id != KDefaultFileId
        or ContainerMo(Archive.streams) != KHeaderVersion
    ):
        raise ValueError("Unrecognized generated boss container")
    Header = ReadHeaderGraph(Archive.require("Header2"), KHeaderVersion)
    Owner = ArchiveNode.RequireNode(Header.FieldsValue["f38"])
    return GetFileRef(Owner).PathValue, FieldInt(Owner.FieldsValue, "f60")


# geometry must use the same plan that regenerated every ordered stream from the decoded design
def ProveBoss(
    Document: CadDocument, Archive: SldprtArchive
) -> tuple[CadDocument, KBossPlan]:
    Locator, Epoch = BossIdentity(Archive)
    Output = RequirePartPath(Locator, Epoch)
    Design = ColdReadInput(Document, PureWindowsPath(Locator).stem)
    PlanValue = PlanNative(Design)
    if not isinstance(
        PlanValue,
        (
            CirclePlan,
            EllipsePlan,
            SizedPlan,
            ChmfPlan,
            SweepIntent,
            TwoStockPlan,
            OpenShellPlan,
        ),
    ):
        raise ValueError("Unsupported generated boss profile")
    Labels = ReadPartLabels(PlanValue)
    Recipe = MakePartRecipe(Labels, Epoch)
    Settings = BindPartIntent(Design, Labels, Recipe, Output)
    if isinstance(PlanValue, SweepIntent):
        ProveSweep(Archive, Design, Settings, PlanValue)
        return Design, PlanValue
    if isinstance(PlanValue, TwoStockPlan):
        Ordered = tuple(MakeStockPart(Design, Settings, PlanValue).StreamsValue.items())
    elif isinstance(PlanValue, ChmfPlan):
        Ordered = tuple(MakeChmfPart(Design, Settings, PlanValue).StreamsValue.items())
    elif isinstance(PlanValue, OpenShellPlan):
        Ordered = tuple(MakeShellPart(Design, Settings, PlanValue).StreamsValue.items())
    else:
        Ordered = tuple(
            MakePlannedPart(Design, Settings, PlanValue).StreamsValue.items()
        )
    if tuple((Record.name, Record.data) for Record in Archive.records) != Ordered:
        raise ValueError("Generated boss streams disagree with the complete design")
    return Design, PlanValue
