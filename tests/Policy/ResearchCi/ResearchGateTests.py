from pathlib import Path as FilePath
from re import search as SearchText
from textwrap import dedent as DedentText

from pytest import mark as TestMark

from tests.Policy.QueueTailTests import ExecuteGate


# real shell execution ensures the small gate refuses every missing failed cancelled or unexpectedly executed prerequisite
@TestMark.parametrize(
    "CheckName,Verdict,IsPassing",
    (
        ("decoding-research", "success", True),
        ("decoding-research", "failure", False),
        ("decoding-research", "skipped", False),
        ("admission", "failure", False),
        ("admission", "skipped", False),
        ("test-plan", "success", False),
        ("test-plan", "failure", False),
        ("test-plan", "cancelled", False),
    ),
)
def CheckScopeGate(
    CheckName: str, Verdict: str, IsPassing: bool, TmpPath: FilePath
) -> None:
    Workflow = (
        FilePath(__file__).resolve().parents[3] / ".github/workflows/MergeQueue.yml"
    )
    GateText = Workflow.read_text(encoding="utf-8").split("  gate:\n", 1)[1]
    NeedsMatch = SearchText(r"needs:\s*\[([^]]+)\]", GateText)
    ScriptMatch = SearchText(r"        run: \|\n([\s\S]+)", GateText)
    assert NeedsMatch is not None and ScriptMatch is not None
    Outcomes = {
        CheckNameValue.strip(): {"result": "skipped"}
        for CheckNameValue in NeedsMatch[1].split(",")
        if CheckNameValue.strip()
    }
    Outcomes["admission"]["result"] = "success"
    Outcomes["decoding-research"]["result"] = "success"
    Outcomes[CheckName]["result"] = Verdict
    ScriptPath = TmpPath / "ResearchGate.sh"
    _ = ScriptPath.write_text(DedentText(ScriptMatch[1]), encoding="utf-8")
    ExecuteGate(ScriptPath, Outcomes, TmpPath, IsPassing, True)
