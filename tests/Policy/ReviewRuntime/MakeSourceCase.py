import json as JsonTools
import lzma as LzmaTools
import os as OsTools
import subprocess as ProcessTools
import sys as SysTools
from pathlib import Path
from typing import cast

from tests.Policy.ReviewRuntime.SourceRecords import SourceContext
from tests.Policy.ReviewRuntime.SeedSourceCase import SeedSourceCase


# a complete collector case must exceed inline policy and source limits without changing the configured review caps
def MakeSourceCase(TmpPath: Path, CaseName: str) -> SourceContext:
    RootPath = Path(__file__).resolve().parents[3]
    Revision = SeedSourceCase(TmpPath)
    FileList: list[dict[str, str]] = []
    for Index in range(73):
        FileName = "Source" + chr(65 + Index // 26) + chr(65 + Index % 26) + ".py"
        Payload = f'KFixture = "{FileName}"\n'.encode() * (60000 if Index == 72 else 8)
        if CaseName == "binary" and Index == 72:
            Payload = LzmaTools.compress(Payload)
        _ = (TmpPath / FileName).write_bytes(Payload)
        FileList.append({"filename": FileName, "status": "added"})
    _ = ProcessTools.run(
        ["git", "add", "."], cwd=TmpPath, check=True, capture_output=True
    )
    _ = ProcessTools.run(
        ["git", "commit", "-qm", "bounded source changes"],
        cwd=TmpPath,
        check=True,
        capture_output=True,
    )
    HeadSha = ProcessTools.run(
        ["git", "rev-parse", "HEAD"],
        cwd=TmpPath,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    Settings = cast(
        dict[str, object],
        JsonTools.loads(
            (
                RootPath / ".agents/skills/standard-pr-practice/ReviewBot.json"
            ).read_text()
        )["AccountReview"],
    )
    Settings["PolicyRevision"] = Revision
    Evidence = {
        "head_sha": HeadSha,
        "base_sha": Revision,
        "merge_base_sha": Revision,
        "review_id": "source:process-fixture",
    }
    (TmpPath / "ReviewInput").mkdir()
    Result = ProcessTools.run(
        [
            SysTools.executable,
            "-P",
            "-c",
            "import json,sys;from Bundle.BuildBundle import BuildBundle;print(BuildBundle(*json.load(sys.stdin)))",
        ],
        input=JsonTools.dumps(
            [
                Evidence,
                {
                    "title": "Complete source process",
                    "body": "Bounded process fixture",
                    "changed_files": 73,
                },
                FileList,
                Settings,
                None,
            ]
        ),
        cwd=TmpPath,
        env={**OsTools.environ, "PYTHONPATH": str(RootPath / ".github/scripts/Review")},
        check=True,
        capture_output=True,
        text=True,
        timeout=120,
    )
    Context = cast(SourceContext, JsonTools.loads(Result.stdout))
    Context["settings"] = Settings
    Context["approval_gate"] = {"passed": True, "reason": "Fixture revision gate"}
    Context["repository_name"] = "fixture/repository"
    _ = (TmpPath / "ReviewInput/Context.json").write_text(JsonTools.dumps(Context))
    _ = (TmpPath / "Files.json").write_text(JsonTools.dumps(FileList))
    Fixture = TmpPath / "docker"
    _ = Fixture.write_text(
        "#!"
        + SysTools.executable
        + "\n"
        + Path(__file__).with_name("ScopedTransport.py").read_text()
    )
    Fixture.chmod(0o700)
    (TmpPath / "ReviewOutput").mkdir()
    return Context
