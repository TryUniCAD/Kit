from dataclasses import replace as ReplaceValue
from hashlib import sha256 as CalcSha
from pathlib import PureWindowsPath

from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Adapter import KSourceBytesKey, NativePartModel
from convert.adapters.solidworks.Core.Preparation.Pockets.ReadPocketDoc import (
    ReadPocketDoc,
)
from convert.adapters.solidworks.Core.Preparation.Readback.CheckColdRead import (
    CheckColdRead,
)
from convert.adapters.solidworks.Core.TypedResolved.Pockets.ReadPocket import ReadPocket
from convert.Commands.Qualified.Pockets.PocketInput import KPocketMetres
from convert.Commands.Qualified.ProjectPartJson import PartProjection
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument


# verified native lengths are the only original geometry required after removing the source archive and solid
def PocketProject(Document: CadDocument) -> CadDocument:
    Payload = Document.metadata.get(KSourceBytesKey)
    if (
        type(Payload) is not bytes
        or CalcSha(Payload).hexdigest() != Document.source.sha256
    ):
        raise ValueError("Pocket edits require the complete original part")
    CheckColdRead(Document, Payload)
    Archive = SldprtArchive.from_bytes(Payload, Document.source.path)
    _, Owner = ReadPocket(NativePartModel(Archive, None), Archive)
    PlanValue = Owner.PlanValue
    Plain = ReadPocketDoc(Document, PureWindowsPath(Owner.Locator).stem)
    Editable = PartProjection(Document, Plain, Owner.Locator, Owner.Epoch)
    Original = {
        "corners": PlanValue.BossValue.VerticesValue,
        "stock_depth": PlanValue.BossValue.DepthValue,
        "center": PlanValue.CircleValue.CenterValue,
        "radius": PlanValue.CircleValue.RadiusValue,
        "cut_depth": PlanValue.EndValue.DepthValue,
    }
    return ReplaceValue(
        Editable, metadata=FreezeMapping({**Editable.metadata, KPocketMetres: Original})
    )
