from json import dumps as DumpJson
from pathlib import Path as FilePath
from tempfile import TemporaryDirectory as TempDirectory

from convert.adapters.Fusion import PrepareNeutral
from convert.adapters.Staging.PathStaging import HasPath, PublishOutput
from interchange import CadDocument


# candidate output stays outside conversion routing and publishes only validated bytes
def PrepareFusion(Source: FilePath, Target: FilePath | None) -> None:
    if (
        Source.suffix.casefold() != ".json"
        or Target is None
        or Target.suffix.casefold() != ".f3d"
    ):
        raise ValueError("Fusion preparation requires SOURCE.json and DESTINATION.f3d")
    if HasPath(Target):
        raise FileExistsError(Target)
    Document = CadDocument.read_json(Source)
    Candidate = PrepareNeutral(Document)
    with TempDirectory(dir=Target.parent, prefix=".kit-") as Directory:
        StagedFile = FilePath(Directory) / "Candidate.f3d"
        if StagedFile.write_bytes(Candidate.Payload) != len(Candidate.Payload):
            raise OSError("incomplete Fusion candidate write")
        PublishOutput(StagedFile, Target, False)
    print(
        DumpJson(
            {
                "status": "prepared",
                "candidate_sha256": Candidate.Digest,
                "candidate_bytes": len(Candidate.Payload),
                "vendor_loadable": False,
                "application_usable": False,
            },
            ensure_ascii=True,
        )
    )
