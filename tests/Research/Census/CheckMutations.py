import json as JsonCodec
import subprocess as Subprocess
from pathlib import Path as FilePath

from tests.Research.Census.AlterOutcome import AlterOutcomeMut


# exact refusal transitions must reject changed sources and modes through the public comparison command
def CheckMutations(
    CensusPath: FilePath,
    TempPath: FilePath,
    CheckArgs: list[str],
    AssetPaths: tuple[str, ...],
) -> None:
    Cases = [
        (CaseName, AssetPaths[0])
        for CaseName in ("missing", "improved", "duplicate", "source", "corpus")
    ]
    Cases.extend(
        (CaseName, AssetPath)
        for AssetPath in AssetPaths
        for CaseName in ("diagnostic", "bytes", "mode")
    )
    for Index, (CaseName, AssetPath) in enumerate(Cases):
        Changed = JsonCodec.loads(CensusPath.read_text())
        AlterOutcomeMut(Changed, CaseName, AssetPath)
        ChangedPath = TempPath / f"{Index}-{CaseName}.json"
        _ = ChangedPath.write_text(JsonCodec.dumps(Changed))
        ChangedRun = Subprocess.run(
            [*CheckArgs, str(ChangedPath)],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        assert ChangedRun.returncode == (
            3
            if CaseName in ("missing", "improved", "diagnostic", "bytes", "mode")
            else 1
        ), ChangedRun.stderr
