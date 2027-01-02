from hashlib import sha256 as DigestBytes
from json import dumps as EncodeJson, loads as DecodeJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess

from pytest import mark as TestMark

from tests.Research.Planning.PlanningTests import PreparePlan


# planning sources contain unicode that must survive generation and comparison on every runner
def BuildPlan(Command: list[str], Expected: int = 0) -> str:
    Process = RunProcess(
        [Command[0], "-X", "utf8", *Command[1:]],
        capture_output=True,
        encoding="utf-8",
        check=False,
    )
    assert Process.returncode == Expected, Process.stderr
    return Process.stderr if Expected else Process.stdout


# schedule exports must retain the primary source even when their targets come from another file
def AssertSplit(PlanPath: FilePath) -> None:
    Output = PlanPath / "Generated"
    Primary = DecodeJson((PlanPath / "Links.json").read_bytes())
    Extra = DecodeJson((PlanPath / "SupplementalLinks.json").read_bytes())
    Hashes = DecodeJson((Output / "Manifest.json").read_bytes())["SourceHashes"]
    for Source in ("Links.json", "SupplementalLinks.json"):
        Digest = DigestBytes((PlanPath / Source).read_bytes()).hexdigest()
        assert Hashes["Documentation/Planning/" + Source] == Digest
    Board = DecodeJson((Output / "BoardData.json").read_bytes())
    assert Board["Links"] == Primary
    TaskIds = [Entry["Id"] for Entry in Primary["ExtraTasks"] + Extra["ExtraTasks"]]
    Items = {Entry["Id"]: Entry for Entry in Board["Items"]}
    assert [
        Entry["Id"] for Entry in Board["Items"] if Entry["Id"] in TaskIds
    ] == TaskIds
    Window = Primary["Schedules"][-1]
    Scheduled = Items[Window["TaskId"]]
    assert Scheduled["ScheduleKind"] == "Supplied window"
    for Field in ("Start", "Finish", "Basis"):
        assert Scheduled[Field] == Window[Field]
    assert Scheduled["Name"] == "Supplemental review"
    assert Scheduled["Exit"] == "Verify the combined task gate"
    assert Scheduled["Exit"] in (Output / "Tasks.md").read_text(encoding="utf-8")
    Links = Primary["ScopeLinks"] + Extra["ScopeLinks"]
    Audit = DecodeJson((Output / "StatusAudit.json").read_bytes())
    assert Audit["ExplicitActiveScopeLinks"] == Links
    ScopeId = Extra["ScopeLinks"][0]["ScopeId"]
    assert Items[ScopeId]["Stages"] == [
        Entry for Entry in Links if Entry["ScopeId"] == ScopeId
    ]


# a supplemental edit must invalidate the affected views without moving its schedule into the second source
def CheckSplitPlan(TmpPath: FilePath) -> None:
    Command = PreparePlan(TmpPath)
    PlanPath = TmpPath / "Documentation/Planning"
    LinkPath = PlanPath / "Links.json"
    ExtraPath = PlanPath / "SupplementalLinks.json"
    Primary = DecodeJson(LinkPath.read_bytes())
    Extra = DecodeJson(ExtraPath.read_bytes())
    TaskRow = Extra["ExtraTasks"][0]
    Windows = Primary["Schedules"]
    Primary["Schedules"] = [
        Entry for Entry in Windows if Entry["TaskId"] != TaskRow["Id"]
    ]
    Primary["Schedules"].append(
        {
            "TaskId": TaskRow["Id"],
            "Start": "2027-01-04",
            "Finish": "2027-01-05",
            "Basis": "Review the additional task",
        }
    )
    assert LinkPath.write_bytes(EncodeJson(Primary).encode()) > 0
    assert "planning views" in BuildPlan(Command)
    TaskRow["Name"] = "Supplemental review"
    TaskRow["Exit"] = "Verify the combined task gate"
    Extra["ScopeLinks"][0]["Boundary"] = "Updated scope from the second input"
    assert ExtraPath.write_bytes(EncodeJson(Extra).encode()) > 0
    Errors = BuildPlan([*Command, "--check"], Expected=1)
    for Output in ("Tasks.md", "BoardData.json", "StatusAudit.json", "Manifest.json"):
        assert Output in Errors
    assert "planning views" in BuildPlan(Command)
    AssertSplit(PlanPath)


# conflicting records must fail across source boundaries even when their descriptive fields differ
@TestMark.parametrize(
    ("Field", "Reason"),
    [
        ("ExtraTasks", "Duplicate parent task IDs"),
        ("ScopeLinks", "Duplicate scope link"),
    ],
)
def CheckDuplicates(TmpPath: FilePath, Field: str, Reason: str) -> None:
    Command = PreparePlan(TmpPath)
    PlanPath = TmpPath / "Documentation/Planning"
    ExtraPath = PlanPath / "SupplementalLinks.json"
    Primary = DecodeJson((PlanPath / "Links.json").read_bytes())
    Extra = DecodeJson(ExtraPath.read_bytes())
    Entry = Primary[Field][0]
    Entry["Name" if Field == "ExtraTasks" else "Boundary"] = "Conflicting description"
    Extra[Field].append(Entry)
    assert ExtraPath.write_bytes(EncodeJson(Extra).encode()) > 0
    assert Reason in BuildPlan(Command, Expected=1)
    assert not (PlanPath / "Generated/Tasks.md").exists()


# missing or shadowed records must not silently erase the second source during regeneration
def CheckPlanKeys(TmpPath: FilePath) -> None:
    Command = PreparePlan(TmpPath)
    PlanPath = TmpPath / "Documentation/Planning"
    ExtraPath = PlanPath / "SupplementalLinks.json"
    Original = ExtraPath.read_bytes()
    Extra = DecodeJson(Original)
    ExtraPath.unlink()
    Errors = BuildPlan(Command, Expected=1)
    assert "FileNotFoundError" in Errors and ExtraPath.name in Errors
    for Field in ("ScopeLinks", "ExtraTasks", "Schedules"):
        assert ExtraPath.write_bytes(EncodeJson({**Extra, Field: []}).encode()) > 0
        Reason = (
            "SupplementalLinks.json requires only ScopeLinks and ExtraTasks"
            if Field == "Schedules"
            else "Missing or invalid planning records for " + Field
        )
        assert Reason in BuildPlan(Command, Expected=1)
    assert ExtraPath.write_bytes(Original) > 0
    for Target in (ExtraPath, PlanPath / "Links.json"):
        Before = Target.read_bytes()
        Shadowed = Before.replace(b"{", b'{"ExtraTasks":[],', 1)
        assert Target.write_bytes(Shadowed) > 0
        assert "Duplicate planning field ExtraTasks" in BuildPlan(Command, Expected=1)
        assert Target.write_bytes(Before) > 0
    assert not (PlanPath / "Generated/Tasks.md").exists()
