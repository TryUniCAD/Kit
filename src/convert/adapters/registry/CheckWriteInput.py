from interchange.document.Models.DocumentModel import CadDocument

from convert.adapters.base.AdapterProtocols import CadWriterAdapter
from convert.adapters.base.Materials.CheckMatWrites import CheckMatWrites
from convert.adapters.registry.CheckCustody import CheckCustody
from convert.adapters.registry.EquationWrite import CheckEquations
from convert.adapters.registry.InchWrite import CheckInchWrite
from convert.adapters.registry.CheckPartSource import CheckPartSource
from convert.adapters.solidworks.Core.Writing.AttachedBox.BoxProof import BoxProof
from convert.adapters.registry.ResearchWrite import CheckResearch
from convert.adapters.registry.SupportWrite import CheckSupports
from convert.Formats.CheckSourceText import CheckSourceText


# shared writer admission must see source evidence before any adapter can stage output
def CheckWriteInput(
    DocumentData: CadDocument,
    AdapterData: CadWriterAdapter,
) -> BoxProof | None:
    CheckCustody(DocumentData, AdapterData)
    CheckMatWrites(DocumentData, AdapterData)
    CheckResearch(DocumentData)
    CheckInchWrite(DocumentData)
    CheckEquations(DocumentData)
    CheckSupports(DocumentData)
    CheckSourceText(DocumentData)
    return CheckPartSource(DocumentData, AdapterData)
