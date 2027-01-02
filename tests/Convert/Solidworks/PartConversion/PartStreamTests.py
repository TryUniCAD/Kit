from io import BytesIO, StringIO
from pathlib import Path as FilePath

from pytest import mark as MarkTests, raises as ExpectError

from convert import open_document as OpenDocument
from tests.Convert.Solidworks.PartConversion.ExportSdkJson import ExportSdkJson
from tests.Convert.Solidworks.PlainWriting.MakeColdSource import MakeColdSource


# a measured export must never overwrite or append to an existing json stream
@MarkTests.parametrize("UseTyped", (False, True), ids=("convert", "write"))
@MarkTests.parametrize("UseText", (False, True), ids=("binary", "text"))
def TestPartStream(TmpPath: FilePath, UseTyped: bool, UseText: bool) -> None:
    Source, Envelope, Digest, FileName = MakeColdSource(TmpPath, "Step")
    Document = OpenDocument(Source, include_brep=False) if UseTyped else Source
    Occupied = StringIO("preserve") if UseText else BytesIO(b"preserve")
    Original = Occupied.getvalue()
    for Offset in (0, len(Original)):
        _ = Occupied.seek(Offset)
        with ExpectError(ValueError):
            ExportSdkJson(Document, Occupied, Envelope)
        assert Occupied.getvalue() == Original and Occupied.tell() == Offset
    Empty = StringIO() if UseText else BytesIO()
    ExportSdkJson(Document, Empty, Envelope)
    _ = Empty.seek(0)
    Model = OpenDocument(Empty, source_format="interchange.json")
    assert Model.source.sha256 == Digest
    assert (
        Model.metadata["solidworks.part_locator"] == rf"C:\KitSdkCandidates\{FileName}"
    )
