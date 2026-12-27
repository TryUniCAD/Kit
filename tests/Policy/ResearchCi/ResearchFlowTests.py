from pathlib import Path as FilePath
from subprocess import run as RunProcess

from pytest import mark as TestMark


# process coverage verifies the selector phase and aggregate requirements across the real command boundary
@TestMark.parametrize(
    "CaseMode",
    (
        "research",
        "runtime-data",
        "manifest",
        "corpus",
        "data-rename",
        "source-rename",
        "unknown-rename",
        "hidden",
        "mixed-data",
        "production",
        "binary",
        "missing-patch",
        "binary-rename",
        "nested-writer",
        "encoder",
        "writer-rename",
        "planning-only",
        "planning-view",
        "companions",
        "mixed",
        "rename",
        "ci",
        "writer",
        "planning-code",
        "large",
        "empty",
        "missing",
        "denied",
        "invalid",
        "diverged",
        "pull",
    ),
)
def CheckScopeFlow(CaseMode: str) -> None:
    RootPath = FilePath(__file__).resolve().parents[3]
    Result = RunProcess(
        ["node", str(RootPath / "tests/Policy/ResearchCi/RunResearch.cjs"), CaseMode],
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert Result.returncode == (
        1 if CaseMode in {"denied", "invalid"} else 0
    ), Result.stderr
    if Result.returncode == 0:
        Scope = "full"
        if CaseMode in {"binary", "runtime-data", "manifest", "corpus", "data-rename"}:
            Scope = "data"
        elif CaseMode in {
            "research",
            "companions",
            "mixed-data",
            "unknown-rename",
            "hidden",
        }:
            Scope = "research"
        assert f"scope={Scope}" in Result.stdout
        assert (
            f"phase={'pull_request' if CaseMode == 'pull' else 'merge_group'}"
            in Result.stdout
        )


# the real aggregate process must accept only scoped skips while retaining every research gate and reported failure
@TestMark.parametrize(
    "CheckName,Verdict,ExitCode",
    (
        ("Decoding research checks", "success", 0),
        ("Decoding research checks", "failure", 1),
        ("Decoding research checks", "skipped", 1),
        ("Queue workload admission", "failure", 1),
        ("Merge queue acceptance", "skipped", 1),
        ("Bandit", "failure", 1),
        ("Bandit", "skipped", 1),
        ("Run the complete test suite", "skipped", 1),
        ("Pyright", "skipped", 1),
        ("Mypy", "skipped", 1),
        ("Python steering", "skipped", 1),
    ),
)
def CheckQueueFlow(
    CheckName: str, Verdict: str, ExitCode: int, TmpPath: FilePath
) -> None:
    RootPath = FilePath(__file__).resolve().parents[3]
    Result = RunProcess(
        [
            "node",
            str(RootPath / "tests/Policy/CiAggregation/RunAggregate.cjs"),
            "queue-research",
            Verdict,
            CheckName,
        ],
        cwd=TmpPath,
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert Result.returncode == ExitCode, Result.stdout + Result.stderr


# the pr command boundary verifies trusted classification independently from binary queue acceptance
@TestMark.parametrize(
    "CaseMode",
    (
        "research",
        "manifest",
        "corpus",
        "runtime-data",
        "production",
        "production-models",
        "production-tests",
        "production-mixed",
        "production-rename",
        "production-emit",
        "production-pack",
        "production-author",
        "planning-tool",
        "planning-board",
        "research-runtime",
        "companions",
        "binary",
        "missing-patch",
        "binary-rename",
        "mixed",
        "rename",
        "writer",
        "nested-writer",
        "planning-only",
        "large",
        "empty",
        "missing",
        "invalid",
        "denied",
        "diverged",
    ),
)
def CheckPrScope(CaseMode: str) -> None:
    RootPath = FilePath(__file__).resolve().parents[3]
    Result = RunProcess(
        [
            "node",
            str(RootPath / "tests/Policy/ResearchCi/RunResearch.cjs"),
            "pr-" + CaseMode,
        ],
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert Result.returncode == (
        1 if CaseMode in {"denied", "invalid"} else 0
    ), Result.stderr
    if Result.returncode == 0:
        assert (
            f"research={str(CaseMode in {'research', 'companions', 'binary', 'missing-patch', 'binary-rename', 'production', 'production-tests', 'manifest', 'corpus', 'runtime-data'}).lower()}"
            in Result.stdout
        )
        assert "phase=pull_request" in Result.stdout


# the command boundary rejects modified workflow graphs and policy from an unaccepted revision
@TestMark.parametrize(
    "CaseMode", ("research", "mixed", "tampered", "missing", "invalid", "denied")
)
def CheckGraphGate(CaseMode: str) -> None:
    RootPath = FilePath(__file__).resolve().parents[3]
    Result = RunProcess(
        ["node", str(RootPath / "tests/Policy/ResearchCi/RunGraph.cjs"), CaseMode],
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert Result.returncode == (
        0 if CaseMode in {"research", "mixed"} else 1
    ), Result.stderr
    if Result.returncode == 0:
        assert f"research={str(CaseMode == 'research').lower()}" in Result.stdout


# trusted nondecoding scope requires native analysis and publishing evidence through the real aggregate process
@TestMark.parametrize(
    "CheckName",
    (
        "PR CodeQL result",
        "Select PR CodeQL scope",
        "PR CodeQL analysis (python)",
        "Publish PR CodeQL (python)",
    ),
)
@TestMark.parametrize("Verdict", ("success", "failure", "skipped", "cancelled"))
def CheckCodeqlGate(CheckName: str, Verdict: str, TmpPath: FilePath) -> None:
    RootPath = FilePath(__file__).resolve().parents[3]
    Result = RunProcess(
        [
            "node",
            str(RootPath / "tests/Policy/CiAggregation/RunAggregate.cjs"),
            "check",
            Verdict,
            CheckName,
            "4",
            "false",
        ],
        cwd=TmpPath,
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert Result.returncode == (0 if Verdict == "success" else 1), (
        Result.stdout + Result.stderr
    )


# the aggregate must allow only planned omissions and reject failures across both data phases
@TestMark.parametrize(
    "Phase,CheckName,Verdict,ExitCode",
    (
        ("queue", "Decoding research checks", "success", 0),
        ("queue", "Decoding research checks", "skipped", 1),
        ("queue", "Decoding research checks", "failure", 1),
        ("queue", "Queue workload admission", "skipped", 1),
        ("queue", "Merge queue acceptance", "skipped", 1),
        ("queue", "Run the complete test suite", "skipped", 0),
        ("queue", "Test suite / Shard (1)", "skipped", 0),
        ("queue", "Bandit", "skipped", 0),
        ("queue", "TruffleHog / remaining", "skipped", 0),
        ("queue", "Gitleaks / shard-8", "skipped", 0),
        ("queue", "Gitleaks / shard-8", "failure", 1),
        ("queue", "CI policy / shard-4", "skipped", 0),
        ("pull", "CI policy / shard-4", "skipped", 0),
        ("queue", "Bandit", "failure", 1),
        ("queue", "Native file compatibility", "skipped", 0),
        ("queue", "Research CLI Windows compatibility", "skipped", 0),
        ("queue", "Pyright", "skipped", 1),
        ("queue", "Mypy", "skipped", 1),
        ("queue", "Python steering", "skipped", 1),
        ("pull", "Test collection preflight", "skipped", 0),
        ("pull", "Conversion contract compatibility", "skipped", 0),
        ("pull", "Conversion contract compatibility", "failure", 1),
        ("pull", "Zizmor", "skipped", 1),
    ),
)
def CheckDataFlow(
    Phase: str, CheckName: str, Verdict: str, ExitCode: int, TmpPath: FilePath
) -> None:
    RootPath = FilePath(__file__).resolve().parents[3]
    Result = RunProcess(
        [
            "node",
            str(RootPath / "tests/Policy/CiAggregation/RunAggregate.cjs"),
            f"{Phase}-research-data",
            Verdict,
            CheckName,
        ],
        cwd=TmpPath,
        capture_output=True,
        text=True,
        timeout=20,
    )
    assert Result.returncode == ExitCode, Result.stdout + Result.stderr
