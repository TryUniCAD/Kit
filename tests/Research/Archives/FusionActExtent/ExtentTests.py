from hashlib import sha256 as DigestBytes
from json import dumps as DumpJson, loads as LoadJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from sys import executable as PythonExe

from tests.Research.FusionClient import RunFusionReader

# the comparison and the independent reader must select identical immutable archives
KStudy = FilePath(__file__).resolve().parents[4] / "re/Fusion/ActExtent"


# a real archive replay must justify every public summary with its separate private trace
def CheckActReplay(TmpPath: FilePath) -> None:
    Evidence = KStudy / "Evidence/Report.json"
    Output = TmpPath / "Replay"
    Command = [
        PythonExe,
        "-I",
        "-B",
        str(KStudy / "Compare.py"),
        "--output",
        str(Output),
        "--expect",
        str(Evidence),
    ]
    Result = RunProcess(
        Command, cwd=TmpPath, capture_output=True, timeout=180, check=False
    )
    assert Result.returncode == 0, Result.stderr
    Report = (Output / "Report.json").read_bytes()
    assert Report == Evidence.read_bytes()
    Traces = (Output / "Traces.json").read_bytes()
    Receipt = LoadJson((Output / "Receipt.json").read_bytes())
    assert Receipt["expected_verified"] is True
    assert Receipt["report_sha256"] == DigestBytes(Report).hexdigest()
    assert Receipt["traces_sha256"] == DigestBytes(Traces).hexdigest()
    Schema = "src/convert/Formats/Fusion/ContainerCodec/Assembly/ActClasses.json"
    assert (
        Receipt["fusion_resources"][Schema]
        == DigestBytes((KStudy.parents[2] / Schema).read_bytes()).hexdigest()
    )
    Summary = LoadJson(Report)
    assert LoadJson(Result.stdout) == Summary["totals"]
    Details = LoadJson(Traces)
    for Group, Fingerprints in (
        (
            "archives",
            {
                Label: Entry["trace_sha256"]
                for Label, Entry in Summary["archives"].items()
            },
        ),
        (
            "comparisons",
            {
                Entry["after"]: Entry["comparison_sha256"]
                for Entry in Summary["comparisons"]
            },
        ),
    ):
        assert Details[Group].keys() == Fingerprints.keys()
        for Label, Content in Details[Group].items():
            Payload = DumpJson(
                Content, sort_keys=True, separators=(",", ":"), ensure_ascii=False
            )
            assert DigestBytes(Payload.encode()).hexdigest() == Fingerprints[Label]
    Refused = RunProcess(
        Command, cwd=TmpPath, capture_output=True, timeout=30, check=False
    )
    assert Refused.returncode == 1
    assert b"unused output directory" in Refused.stderr
    assert (Output / "Report.json").read_bytes() == Report


# keeping the same total length must not let a false typed boundary pass verification
def CheckActDrift(TmpPath: FilePath) -> None:
    Changed = LoadJson((KStudy / "Evidence/Report.json").read_bytes())
    Edited = Changed["archives"]["scale-body/scale_factor"]
    Edited["typed_end"] += Edited["residual_bytes"]
    Edited["residual_bytes"] = 0
    Expected = TmpPath / "Changed.json"
    _ = Expected.write_text(
        DumpJson(Changed, sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    Output = TmpPath / "Unverified"
    Result = RunProcess(
        [
            PythonExe,
            "-I",
            "-B",
            str(KStudy / "Compare.py"),
            "--output",
            str(Output),
            "--expect",
            str(Expected),
        ],
        cwd=TmpPath,
        capture_output=True,
        timeout=180,
        check=False,
    )
    assert Result.returncode == 1
    assert b"ACT report differs" in Result.stderr
    assert not Output.exists()


# a measured revision owner cannot qualify the residual in the strict scale projection
def CheckActScale(TmpPath: FilePath) -> None:
    Output = TmpPath / "Strict"
    Samples = LoadJson((KStudy / "Evidence/Report.json").read_bytes())["archives"]
    Result = RunFusionReader(
        [
            "--manifest",
            str(KStudy / "Corpus.json"),
            "--asset",
            Samples["scale-body"]["path"],
            "--asset",
            Samples["scale-body/scale_factor"]["path"],
            "--output",
            str(Output),
        ]
    )
    assert Result.returncode == 3, Result.stderr
    Summary = LoadJson((Output / "summary.json").read_bytes())
    Baseline, Edited = Summary["assets"]
    assert Baseline["outcome"] == "decoded" and Baseline["reader_mode"] == "strict"
    assert Edited["outcome"] == "rejected"
    assert (
        Edited["reason"]
        == "Native Scale strict projection retains unqualified bulk stream slack"
    )
    assert Summary["allow_partial"] is False
    assert Summary["portable_complete"] is False
