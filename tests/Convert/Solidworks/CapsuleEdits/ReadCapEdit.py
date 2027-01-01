from hashlib import sha256 as CalcSha

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Core.Adapter import KSourceBytesKey
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumUnits import UnitSystem
from tests.Convert.Solidworks.CapsuleWriting.CapsulePrepTests import PrepareProfile
from tests.Convert.Solidworks.CapsuleWriting.MakeCapsuleDoc import MakeCapsuleDoc


# the same public depth must remain editable in both read modes despite the two native display scales
def ReadCapEdit(
    Support: str,
    UnitsValue: UnitSystem,
    Quick: bool,
    Geometry: bool,
    DepthMetres: float | None = None,
) -> CadDocument:
    Source = MakeCapsuleDoc(Support, DepthMetres, UnitsValue)
    Payload, _ = PrepareProfile(Source, Quick)
    Original = OpenDocument(
        Payload, source_format="solidworks.sldprt", include_brep=Geometry
    )
    assert (Original.brep is not None) is Geometry
    assert Original.metadata[KSourceBytesKey] == Payload
    assert Original.source.sha256 == CalcSha(Payload).hexdigest()
    (Driver,) = Original.parameters
    assert Driver.value.unit == "mm" and Driver.name == "D1"
    return Original
