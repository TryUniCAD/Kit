import json as JsonTools
import sys as SysTools
from pathlib import Path

from ReadSourcesMut import ReadSourcesMut
from Budget.FitContextMut import FitContextMut
from Input.MakeContext import MakeContext
from Input.ReadSource import ReadSource


# bounded source coverage must remain explicit so incomplete input can never receive automatic approval
def BuildContext(
    Evidence: dict[str, object],
    PullData: dict[str, object],
    FileList: list[dict[str, object]],
    Settings: dict[str, object],
    RequestId: int | None = None,
) -> str:
    Context = MakeContext(Evidence, PullData, Settings, RequestId)
    Context["policy"] = {
        FileName: ReadSource(str(Settings["PolicyRevision"]), FileName)
        for FileName in (
            "AGENTS.md",
            "Roadmap.md",
            ".agents/skills/standard-pr-practice/SKILL.md",
            "Documentation/Planning/Generated/Tasks.md",
            "Documentation/Planning/Generated/Deliveries.md",
            "Documentation/Reference/Operations/CadSuccessCriteria.md",
        )
    }
    Sources = ReadSourcesMut(FileList, Evidence, Context)
    return FitContextMut(Context, Evidence, Settings, Sources)


if __name__ == "__main__":
    print(BuildContext(**JsonTools.loads(Path(SysTools.argv[1]).read_text())))
