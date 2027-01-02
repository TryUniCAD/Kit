from dataclasses import replace as ReplaceValue
from hashlib import sha256 as CalcSha
from pathlib import PureWindowsPath

from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Adapter import KSourceBytesKey
from convert.adapters.solidworks.Core.Preparation.Capsules.ReadCapInput import (
    ReadCapInput,
)
from convert.adapters.solidworks.Core.Preparation.Readback.CheckColdRead import (
    CheckColdRead,
)
from convert.adapters.solidworks.Core.TypedResolved.Capsules.ProveCapsule import (
    CapLengthUnit,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ProveBoss import (
    BossIdentity,
)
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.Commands.Qualified.Capsules.CapInput import (
    KCapDepth,
    KCapPoints,
    KCapUnits,
)
from convert.Commands.Qualified.Capsules.NativeCapInput import CheckCapScale
from convert.Commands.Qualified.ProjectPartJson import PartProjection
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument


# complete cold verification must precede removing the source payload and derived topology
def CapProjection(Document: CadDocument) -> CadDocument:
    Payload = Document.metadata.get(KSourceBytesKey)
    if (
        type(Payload) is not bytes
        or CalcSha(Payload).hexdigest() != Document.source.sha256
    ):
        raise ValueError("Capsule edits require the complete original part")
    CheckColdRead(Document, Payload)
    Archive = SldprtArchive.from_bytes(Payload, Document.source.path)
    Locator, Epoch = BossIdentity(Archive)
    Units = CapLengthUnit(ReadNativeLink(Archive, 0))
    Plain = ReadCapInput(Document, PureWindowsPath(Locator).stem)
    (Profile,) = Document.sketches
    CheckCapScale(Plain, Profile.attributes[KCapPoints])
    Editable = PartProjection(Document, Plain, Locator, Epoch)
    (Driver,) = Document.parameters
    Metadata = FreezeMapping(
        {
            **Editable.metadata,
            KCapPoints: Profile.attributes[KCapPoints],
            KCapDepth: Driver.attributes["native_value"],
            KCapUnits: Units,
        }
    )
    return ReplaceValue(Editable, metadata=Metadata)
