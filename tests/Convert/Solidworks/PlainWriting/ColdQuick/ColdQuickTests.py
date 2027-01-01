from hashlib import sha256 as CalcSha
from io import BytesIO
from pathlib import Path as FilePath

from pytest import mark as MarkTests

from convert import convert as ConvertFile
from convert import open_document as OpenDocument, write_document as WriteDocument
from tests.Convert.Solidworks.PlainWriting.ColdQuick.ColdQuickCase import ColdQuickCase


# both measured polygons must survive ordinary file interchange without the original archive or a matching host compressor
@MarkTests.parametrize("RoleName", ("Skew", "Step"))
def TestQuickFile(TmpPath: FilePath, RoleName: str) -> None:
    Authored, Values, Digest = ColdQuickCase(RoleName)
    Source = TmpPath / "Source.SLDPRT"
    SinkValue = BytesIO()
    Initial = WriteDocument(
        Authored, SinkValue, destination_format="solidworks.sldprt", values=Values
    )
    _ = Source.write_bytes(SinkValue.getvalue())
    assert (
        Initial.application_usable and Initial.vendor_loadable and not Initial.dropped
    )
    assert CalcSha(Source.read_bytes()).hexdigest() == Digest
    Model = TmpPath / "Editable.json"
    Export = ConvertFile(Source, Model, write_values=Values, allow_carrier=False)
    assert not Export.dropped and Export.document.source.sha256 == Digest
    Source.unlink()
    Payload = Model.read_bytes()
    assert b"solidworks_source_bytes" not in Payload and b"$bytes" not in Payload
    Target = TmpPath / "Restored.SLDPRT"
    Output = BytesIO()
    Restored = ConvertFile(
        Model,
        Output,
        destination_format="solidworks.sldprt",
        write_values={**Values, "solidworks_classic_deflate": False},
        allow_carrier=False,
    )
    _ = Target.write_bytes(Output.getvalue())
    assert (
        Restored.application_usable
        and Restored.vendor_loadable
        and not Restored.dropped
    )
    assert CalcSha(Target.read_bytes()).hexdigest() == Digest
    Fresh = OpenDocument(Target)
    assert Fresh.brep is not None and Fresh.sketches[0].closed_profile_entity_ids
    assert Fresh.parameters[0].value == Authored.parameters[0].value
