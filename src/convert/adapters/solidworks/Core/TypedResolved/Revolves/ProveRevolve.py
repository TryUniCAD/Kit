from dataclasses import replace as ReplaceValue
from pathlib import PureWindowsPath
from convert.adapters.solidworks.Archive.Construction.Revolves.Part.MakeRevPart import (
    MakeRevPart,
)
from convert.adapters.solidworks.Archive.Construction.Revolves.Neutral.RevolvePlan import (
    RevolvePlan,
)
from convert.adapters.solidworks.Archive.Construction.Revolves.Neutral.ProjectRevolve import (
    ProjectRevolve,
)
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Preparation.MakePartRecipe import MakePartRecipe
from convert.adapters.solidworks.Core.Preparation.RequirePartPath import RequirePartPath
from convert.adapters.solidworks.Core.Preparation.Revolve.Readback.ReadRevInput import (
    ReadRevInput,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ProveBoss import (
    BossIdentity,
)
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.Revolves.Projection.ApplyRevDoc import (
    ApplyRevDoc,
)
from convert.adapters.solidworks.Core.TypedResolved.Revolves.ReadRevOwners import (
    ReadRevOwners,
)
from interchange.document.Models.DocumentModel import CadDocument


# independently rebuilding all ordered streams prevents an edited end, unrelated body or stale configuration from authorizing a solid
def ProveRevolve(
    Document: CadDocument, Archive: SldprtArchive
) -> tuple[CadDocument, RevolvePlan]:
    Locator, Epoch = BossIdentity(Archive)
    Output = RequirePartPath(Locator, Epoch)
    LinkValue = ReadNativeLink(Archive, 0)
    (Owner,) = ReadRevOwners(LinkValue)
    Result = ApplyRevDoc(Document, LinkValue, Owner)
    Result.assert_valid()
    Design = ReadRevInput(Result, PureWindowsPath(Locator).stem)
    PlanValue = ProjectRevolve(Design)
    Recipe = ReplaceValue(MakePartRecipe(PlanValue, Epoch), OutputValue=Output)
    Prepared = MakeRevPart(Design, Recipe)
    if tuple((Record.name, Record.data) for Record in Archive.records) != tuple(
        Prepared.StreamsValue.items()
    ):
        raise ValueError(
            "generated revolution archive disagrees with its complete design"
        )
    return Result, PlanValue
