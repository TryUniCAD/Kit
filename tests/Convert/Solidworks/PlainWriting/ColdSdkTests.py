from hashlib import sha256 as CalcSha
from io import BytesIO, StringIO
from pathlib import Path as FilePath

from pytest import mark as MarkTests

from convert import convert as ConvertFile
from convert.api.ApiOpen import OpenDocument
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from tests.Convert.Solidworks.PlainWriting.MakeColdSource import MakeColdSource


# independently measured profiles must reconstruct through the public sdk without the original archive
@MarkTests.parametrize("RoleName", ("Skew", "Step"))
def TestSdkPart(TmpPath: FilePath, RoleName: str) -> None:
    Source, Envelope, Digest, NameValue = MakeColdSource(TmpPath, RoleName)
    Values = {KPartMeasureOpt: Envelope}
    Target = TmpPath / "Model.json"
    Export = ConvertFile(Source, Target, write_values=Values)
    assert Export.source_format == "solidworks.sldprt"
    assert Export.destination_format == "interchange.json"
    assert not Export.dropped
    Source.unlink()
    Model = Target.read_text(encoding="utf-8")
    assert "solidworks_source_bytes" not in Model and "$bytes" not in Model
    assert Export.document.to_json() == OpenDocument(Target).to_json()
    assert Export.document.parameters[0].name == "D1"
    assert Export.document.source.sha256 == Digest
    Locator = rf"C:\KitSdkCandidates\{NameValue}"
    Stream = BytesIO()
    Restored = ConvertFile(
        StringIO(Model),
        Stream,
        source_format="interchange.json",
        destination_format="solidworks.sldprt",
        write_values={**Values, "final_destination": Locator},
        allow_carrier=False,
    )
    assert Restored.source_format == "interchange.json"
    assert Restored.destination_format == "solidworks.sldprt"
    assert (
        Restored.application_usable
        and Restored.vendor_loadable
        and not Restored.dropped
    )
    assert CalcSha(Stream.getvalue()).hexdigest() == Digest
    Fresh = OpenDocument(Stream.getvalue(), SourceFormat="solidworks.sldprt")
    assert Fresh.brep is not None and Fresh.sketches[0].closed_profile_entity_ids
    assert Fresh.parameters[0].value == Export.document.parameters[0].value
