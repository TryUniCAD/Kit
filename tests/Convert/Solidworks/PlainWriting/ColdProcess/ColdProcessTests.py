from hashlib import sha256 as CalcSha
from pathlib import Path as FilePath

from pytest import mark as TestMark

from convert.api import open_document as OpenDocument
from tests.Convert.Solidworks.PlainWriting.ColdProcess.RunColdWorker import (
    RunColdWorker,
)
from tests.Convert.Solidworks.PlainWriting.LeaseMeasPath import LeaseMeasPath
from tests.Convert.Solidworks.PlainWriting.MakeColdSource import MakeColdSource
from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import KMeasuredCases


# both measured profiles must reproduce their exact archive after the original file is removed
@TestMark.parametrize("RoleName", ("Skew", "Step"))
def TestColdProcess(TmpPath: FilePath, RoleName: str) -> None:
    Source, Envelope, Digest, NameValue = MakeColdSource(TmpPath, RoleName)
    Document = OpenDocument(Source.read_bytes())
    Source.unlink()
    _, Corners, Depth = KMeasuredCases[RoleName]
    Request: dict[str, object] = {
        "role": RoleName,
        "locator": rf"C:\KitSdkCandidates\{NameValue}",
        "output_sha256": Digest,
        "authored_depth_mm": Depth,
        "evidence": Envelope,
        "document": Document.to_json(indent=None),
    }
    with LeaseMeasPath(TmpPath, NameValue) as Target:
        Report = RunColdWorker(TmpPath, Target, Request)
        Payload = Target.read_bytes()
        assert CalcSha(Payload).hexdigest() == Digest == Report["sha256"]
        assert len(Payload) == Report["bytes"]
    assert Report["role"] == RoleName
    assert Report["editor_depth_mm"] == Report["authored_depth_mm"] == Depth
    assert Report["point_count"] == len(Corners)
    assert Report["native_direction"] == "N_Axis"
    assert Report["native_transfers"] == len(Document.capabilities)
    assert Report["normal_routes"] == 3
    assert Report["staged_file_writes"] == 1
    assert Report["runtime_input_reads"] == 0
    assert Report["other_destination_refused"] is True
    assert Report["measured_json_export"] is True
    assert Report["refusals_both_routes"] == [
        "unknown_metadata",
        "changed_topology",
        "changed_source_hash",
        "changed_retained_bytes",
    ]
