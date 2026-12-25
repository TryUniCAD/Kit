import subprocess as ProcessTools
from pathlib import Path
from shutil import copyfile


# the queue fixture must use the exact request emitted by the real workflow script
def DispatchOpening(TmpPath: Path, Settings: dict[str, str]) -> str:
    Scripts = Path(Settings["PYTHONPATH"])
    Workflow = (Scripts.parents[1] / "workflows/ReviewRequest.yml").read_text()
    _ = copyfile(
        Path(__file__).with_name("DispatchFixture.cjs"), TmpPath / "DispatchFixture.cjs"
    )

    # the protected handler must consume the exact metadata emitted by the checked in dispatcher
    def RunDispatch(Action: str) -> str:
        Dispatch = ProcessTools.run(
            ["node", "-", Action],
            input='const { context, github } = require("./DispatchFixture.cjs");'
            + "\n(async () => {\n"
            + Workflow.split("script: |\n", 1)[1]
            + "\n})();\n",
            cwd=TmpPath,
            env=Settings,
            text=True,
            capture_output=True,
            timeout=15,
        )
        assert Dispatch.returncode == 0, Dispatch.stderr
        return Dispatch.stdout

    for Action in ("reopened", "synchronize", "edited", "ready_for_review"):
        assert RunDispatch(Action) == ""
    return RunDispatch("opened")
