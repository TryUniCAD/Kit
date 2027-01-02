from hashlib import sha256 as CalcSha
from io import BytesIO
from pathlib import Path as FilePath

from pytest import mark as TestMark

from convert.api import open_document as OpenDocument, write_document as WriteDocument
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from tests.Convert.Solidworks.PlainWriting.ColdProcess.RunColdWorker import (
    RunColdWorker,
)
from tests.Convert.Solidworks.PlainWriting.LeaseMeasPath import LeaseMeasPath
from tests.Convert.Solidworks.PlainWriting.MakeColdSource import MakeColdSource


# a clean interpreter must rebuild both destinations from only the editable model and its measurement
@TestMark.parametrize("RoleName", ("Skew", "Step"))
def TestRestoreJson(TmpPath: FilePath, RoleName: str) -> None:
    Source, Envelope, Digest, NameValue = MakeColdSource(TmpPath, RoleName)
    Document = OpenDocument(Source.read_bytes(), source_format="solidworks.sldprt")
    Source.unlink()
    Output = BytesIO()
    Export = WriteDocument(
        Document,
        Output,
        destination_format="interchange.json",
        allow_carrier=False,
        values={KPartMeasureOpt: Envelope},
    )
    Model = Output.getvalue().decode("utf-8")
    assert (
        not Export.dropped
        and "$bytes" not in Model
        and "solidworks_source_bytes" not in Model
    )
    Request: dict[str, object] = {
        "role": RoleName,
        "locator": rf"C:\KitSdkCandidates\{NameValue}",
        "output_sha256": Digest,
        "evidence": Envelope,
        "document": Model,
        "archive_free": True,
    }
    with LeaseMeasPath(TmpPath, NameValue) as Target:
        Report = RunColdWorker(TmpPath, Target, Request)
        Payload = Target.read_bytes()
        assert CalcSha(Payload).hexdigest() == Digest == Report["sha256"]
    assert Report["archive_free"] is True and Report["role"] == RoleName
    assert Report["normal_routes"] == 2 and Report["staged_file_writes"] == 1
    assert Report["runtime_input_reads"] == 0
    assert OpenDocument(Payload, source_format="solidworks.sldprt") == Document
