from dataclasses import replace as ReplaceValue
from pathlib import PureWindowsPath

from convert.adapters.solidworks.Archive.Construction.OffsetPlane.MakeOffPart import (
    MakeOffPart,
)
from convert.adapters.solidworks.Archive.Construction.Part.CheckPartInput import (
    CheckPartInput,
)
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Preparation.MakePartRecipe import MakePartRecipe
from convert.adapters.solidworks.Core.Preparation.OffsetPlane.PlanOffPart import (
    PlanOffPart,
)
from convert.adapters.solidworks.Core.Preparation.OffsetPlane.ReadOffInput import (
    ReadOffInput,
)
from convert.adapters.solidworks.Core.Preparation.RequirePartPath import RequirePartPath
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ProveBoss import (
    BossIdentity,
)
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.Projection.ApplyOffDoc import (
    ApplyOffDoc,
)
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.ReadOffOwners import (
    ReadOffOwners,
)
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from interchange.document.Models.DocumentModel import CadDocument


# separately constructing the neutral design must reproduce the header and every ordered stream before geometry is available
def ProveOffset(
    Document: CadDocument, Archive: SldprtArchive
) -> tuple[CadDocument, CadDocument]:
    Locator, Epoch = BossIdentity(Archive)
    Output = RequirePartPath(Locator, Epoch)
    Linked = ReadNativeLink(Archive, 0)
    Owner = ReadOffOwners(Linked)
    Bound = ApplyOffDoc(Document, Linked, Owner)
    Bound.assert_valid()
    Design = ReadOffInput(Bound, PureWindowsPath(Locator).stem)
    PlanValue, Datum = PlanOffPart(Design)
    Recipe = MakePartRecipe(PlanValue, Epoch)
    Settings = ReplaceValue(
        Recipe,
        OutputValue=Output,
        SystemValue=ReplaceValue(Recipe.SystemValue, OriginAxis=PlanValue.AxisValue),
    )
    CheckPartInput(
        Design,
        Settings,
        PlanValue,
        (Datum.NameValue,),
        OriginAxis=PlanValue.AxisValue,
    )
    Prepared = MakeOffPart(PlanValue, Datum, Settings)
    if tuple((Record.name, Record.data) for Record in Archive.records) != tuple(
        Prepared.StreamsValue.items()
    ):
        raise ValueError("generated offset part disagrees with its complete design")
    return Bound, Design
