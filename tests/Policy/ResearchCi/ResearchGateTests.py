from pathlib import Path as FilePath
from re import search as SearchText
from textwrap import dedent as DedentText

from pytest import mark as TestMark

from tests.Policy.QueueTailTests import ExecuteGate


# real shell execution retains full candidate prerequisites alongside research artifact checks
@TestMark.parametrize("Scope", ("research", "data"))
@TestMark.parametrize(
    "CheckName,Verdict,IsPassing",
    (
        ("decoding-research", "success", True),
        ("decoding-research", "failure", False),
        ("decoding-research", "skipped", False),
        ("admission", "failure", False),
        ("admission", "skipped", False),
        ("test-plan", "success", True),
        ("test-plan", "failure", False),
        ("test-plan", "cancelled", False),
        ("test-plan", "skipped", False),
        ("analyze", "skipped", True),
        ("analyze", "success", False),
    ),
)
def CheckScopeGate(
    CheckName: str, Verdict: str, IsPassing: bool, TmpPath: FilePath, Scope: str
) -> None:
    Workflow = (
        FilePath(__file__).resolve().parents[3] / ".github/workflows/MergeQueue.yml"
    )
    GateText = Workflow.read_text(encoding="utf-8").split("  gate:\n", 1)[1]
    NeedsMatch = SearchText(r"needs:\s*\[([^]]+)\]", GateText)
    ScriptMatch = SearchText(r"        run: \|\n([\s\S]+)", GateText)
    assert NeedsMatch is not None and ScriptMatch is not None
    Outcomes = {
        CheckNameValue.strip(): {"result": "skipped" if Scope == "data" else "success"}
        for CheckNameValue in NeedsMatch[1].split(",")
        if CheckNameValue.strip()
    }
    Outcomes["analyze"]["result"] = "skipped"
    Outcomes["admission"]["result"] = "success"
    Outcomes["decoding-research"]["result"] = "success"
    if Scope == "data" and CheckName == "test-plan":
        IsPassing = Verdict == "skipped"
    Outcomes[CheckName]["result"] = Verdict
    ScriptPath = TmpPath / "ResearchGate.sh"
    _ = ScriptPath.write_text(DedentText(ScriptMatch[1]), encoding="utf-8")
    ExecuteGate(ScriptPath, Outcomes, TmpPath, IsPassing, Scope)
