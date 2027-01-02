from dataclasses import replace as ReplaceValue
from hashlib import sha256 as CalcSha
from pathlib import PureWindowsPath

from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Adapter import KSourceBytesKey
from convert.adapters.solidworks.Core.Preparation.OffsetPlane.ReadOffInput import (
    ReadOffInput,
)
from convert.adapters.solidworks.Core.Preparation.Readback.CheckColdRead import (
    CheckColdRead,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ProveBoss import (
    BossIdentity,
)
from convert.Commands.Qualified.Offsets.OffsetInput import (
    KOffReversed,
    KOffsetMetres,
    IsOffReverse,
    SetOffUnits,
)
from convert.Commands.Qualified.ProjectPartJson import PartProjection
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument


# verify the original full or design read before exposing editable dimensions without retaining archive payloads
def OffProjection(Document: CadDocument) -> CadDocument:
    Payload = Document.metadata.get(KSourceBytesKey)
    if (
        type(Payload) is not bytes
        or CalcSha(Payload).hexdigest() != Document.source.sha256
    ):
        raise ValueError("Offset edits need the complete original part")
    CheckColdRead(Document, Payload)
    Locator, Epoch = BossIdentity(
        SldprtArchive.from_bytes(Payload, Document.source.path)
    )
    Plain = ReadOffInput(Document, PureWindowsPath(Locator).stem)
    Distance, _, Depth = Plain.parameters
    Travel = RequireScalar(Distance.value.value)
    Height = RequireScalar(Depth.value.value)
    Display = SetOffUnits(Plain, Travel / 0.001, Height / 0.001, "mm")
    Editable = PartProjection(Document, Display, Locator, Epoch)
    return ReplaceValue(
        Editable,
        metadata=FreezeMapping(
            {
                **Editable.metadata,
                KOffsetMetres: (Travel, Height),
                KOffReversed: IsOffReverse(Plain),
            }
        ),
    )
