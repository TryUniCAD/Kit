from __future__ import annotations

from typing import TYPE_CHECKING

from interchange.document.Models.DocumentModel import CadDocument

from convert.adapters.base.AdapterProtocols import CadWriterAdapter
from convert.adapters.base.ContractTypes import KTargetType
from convert.adapters.base.Drawing.CheckDrawWrites import CheckDrawWrites
from convert.adapters.base.Materials.CheckMatState import CheckMatState
from convert.adapters.base.Materials.CheckMatWrites import CheckMatWrites
from convert.adapters.registry.CheckCustody import CheckCustody
from convert.adapters.registry.EquationWrite import CheckEquations
from convert.adapters.registry.InchWrite import CheckInchWrite
from convert.adapters.registry.NativeHistory import CheckHistory
from convert.adapters.registry.ResearchWrite import CheckResearch
from convert.adapters.registry.SupportWrite import CheckSupports
from convert.Formats.CheckSourceText import CheckSourceText

if TYPE_CHECKING:
    from convert.adapters.solidworks.Core.Writing.AttachedBox.BoxProof import BoxProof


# shared writer admission must see source evidence and selected native ownership before any adapter can stage output
def CheckWriteInput(
    DocumentData: CadDocument,
    AdapterData: CadWriterAdapter,
    TargetData: KTargetType | None = None,
) -> BoxProof | None:
    from convert.adapters.solidworks.Core.Preparation.OffsetPlane.IsOffRead import (
        IsOffRead,
    )
    from convert.adapters.solidworks.Core.Preparation.Readback.IsColdRead import (
        IsColdRead,
    )
    from convert.adapters.solidworks.Core.Preparation.Revolve.Readback.IsRevRead import (
        IsRevRead,
    )
    from convert.adapters.solidworks.Core.Writing.AttachedBox.IsBoxSource import (
        IsBoxSource,
    )
    from convert.adapters.solidworks.Core.Writing.SldprtWriter import SldprtWriter

    CheckCustody(DocumentData, AdapterData)
    if AdapterData.info.format_id != "interchange.json":
        CheckMatState(DocumentData)
    CheckResearch(DocumentData)
    CheckInchWrite(DocumentData)
    CheckEquations(DocumentData)
    CheckSupports(DocumentData)
    CheckSourceText(DocumentData)
    ProofValue = None
    if type(AdapterData) is SldprtWriter and IsBoxSource(DocumentData):
        from convert.adapters.solidworks.Core.Writing.AttachedBox.FindBoxProof import (
            FindBoxProof,
        )

        ProofValue = FindBoxProof(AdapterData, DocumentData)
    if ProofValue is None and (
        type(AdapterData) is not SldprtWriter
        or not (
            IsColdRead(DocumentData)
            or IsRevRead(DocumentData)
            or IsOffRead(DocumentData)
        )
    ):
        CheckHistory(DocumentData, AdapterData, TargetData)
    CheckDrawWrites(DocumentData, AdapterData)
    CheckMatWrites(DocumentData, AdapterData)
    return ProofValue
