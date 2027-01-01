from pathlib import PureWindowsPath

from convert.adapters.solidworks.Archive.Construction.Model.GraphValue import FieldInt
from convert.adapters.solidworks.Archive.Construction.Part.MakePlannedPart import (
    MakePlannedPart,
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
from convert.adapters.solidworks.Core.Preparation.Circle.IsCirclePart import (
    IsCirclePart,
)
from convert.adapters.solidworks.Core.Preparation.Circle.PlanCircle import PlanCircle
from convert.adapters.solidworks.Core.Preparation.Ellipse.PlanEllipse import PlanEllipse
from convert.adapters.solidworks.Core.Preparation.MakePartRecipe import MakePartRecipe
from convert.adapters.solidworks.Core.Preparation.Readback.ColdReadInput import (
    ColdReadInput,
)
from convert.adapters.solidworks.Core.Preparation.RequirePartPath import RequirePartPath
from interchange.document.Models.DocumentModel import CadDocument


# the typed self reference supplies both save time and name without resolving any external path
def ConicIdentity(Archive: SldprtArchive) -> tuple[str, int]:
    if (
        Archive.format_version != 4
        or Archive.file_id != KDefaultFileId
        or ContainerMo(Archive.streams) != KHeaderVersion
    ):
        raise ValueError("Unrecognized generated conic container")
    Header = ReadHeaderGraph(Archive.require("Header2"), KHeaderVersion)
    Owner = ArchiveNode.RequireNode(Header.FieldsValue["f38"])
    return GetFileRef(Owner).PathValue, FieldInt(Owner.FieldsValue, "f60")


# regenerated stream equality proves the complete profile and datum before any analytic solid is attached
def ProveConic(Document: CadDocument, Archive: SldprtArchive) -> CadDocument:
    Locator, Epoch = ConicIdentity(Archive)
    Output = RequirePartPath(Locator, Epoch)
    Design = ColdReadInput(Document, PureWindowsPath(Locator).stem)
    PlanValue = PlanCircle(Design) if IsCirclePart(Design) else PlanEllipse(Design)
    Recipe = MakePartRecipe(PlanValue, Epoch)
    Settings = BindPartIntent(Design, PlanValue, Recipe, Output)
    Generated = MakePlannedPart(Design, Settings, PlanValue)
    if tuple((Record.name, Record.data) for Record in Archive.records) != tuple(
        Generated.StreamsValue.items()
    ):
        raise ValueError("Generated conic streams disagree with the complete design")
    return Design
