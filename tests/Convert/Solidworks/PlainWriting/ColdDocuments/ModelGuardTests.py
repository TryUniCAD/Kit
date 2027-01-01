from dataclasses import replace as ReplaceValue
from io import BytesIO
from json import loads as LoadJson
from pathlib import Path as FilePath

from pytest import mark as MarkTests, raises as ExpectError

from convert import convert as ConvertFile
from convert import open_document as OpenDocument, write_document as WriteDocument
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from tests.Convert.Solidworks.PlainWriting.MakeColdSource import MakeColdSource
from tests.Convert.Solidworks.PlainWriting.MakeEditSource import KEditRoot


# neither direction may touch a caller destination when the model or its measured proof is invalid
@MarkTests.parametrize("IsExport", (True, False), ids=("export", "restore"))
def TestModelGuard(TmpPath: FilePath, IsExport: bool) -> None:
    Source, Envelope, _, NameValue = MakeColdSource(TmpPath, "Step")
    Target: FilePath | BytesIO
    if IsExport:
        Model = OpenDocument(Source)
        Target = TmpPath / "Existing.json"
        _ = Target.write_bytes(b"untouched")
        Format = "interchange.json"
    else:
        Model = ConvertFile(
            Source,
            BytesIO(),
            destination_format="interchange.json",
            write_values={KPartMeasureOpt: Envelope},
        ).document
        Target = BytesIO()
        Format = "solidworks.sldprt"
    Source.unlink()
    Other = LoadJson((KEditRoot / "BaselineReconstruction.json").read_bytes())
    Wrong = {**Envelope, "receipt": Other["receipt"]}
    Forged = ReplaceValue(Model, source=ReplaceValue(Model.source, sha256="f" * 64))
    Changed = ReplaceValue(Model, metadata={**Model.metadata, "extra": "unmapped"})
    for Document, Proof, Validate, Config, Reason in (
        (Model, Wrong, True, None, "no unique exact native measurement"),
        (Forged, Envelope, True, None, None),
        (Changed, Envelope, True, None, None),
        (Model, Envelope, False, None, "requires validation"),
        (Model, Envelope, True, "Missing", "configuration is unavailable"),
    ):
        Values: dict[str, object] = {KPartMeasureOpt: Proof}
        if not IsExport:
            Values["final_destination"] = rf"C:\KitSdkCandidates\{NameValue}"
        with ExpectError(ValueError, match=Reason):
            _ = WriteDocument(
                Document,
                Target,
                destination_format=Format,
                overwrite=True,
                validate=Validate,
                configuration=Config,
                values=Values,
            )
        if isinstance(Target, FilePath):
            assert Target.read_bytes() == b"untouched"
        else:
            assert not Target.getvalue() and Target.tell() == 0
