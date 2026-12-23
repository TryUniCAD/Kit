from subprocess import run as RunProcess
from sys import executable as PythonBinary, version_info as PythonVersion

from pytest import mark as MarkTests

from tests.Convert.Formats.FusionCodec.Documents.Graphics.GraphicsSources import (
    KGraphicSources,
    KRepoRoot,
)


# real saved archives must reach wire decoding rather than fail at codec construction
@MarkTests.skipif(
    PythonVersion < (3, 14), reason="native Fusion fixture requires ZIP Zstandard"
)
@MarkTests.parametrize("OptimizeFlag", ((), ("-O",)))
def TestSceneProbe(OptimizeFlag: tuple[str, ...]) -> None:
    Process = RunProcess(
        [
            PythonBinary,
            *OptimizeFlag,
            str(
                KRepoRoot
                / "re/Fusion/Reconstruction/ReaderCoverage/SceneStreams/Probe.py"
            ),
            *(str(Source) for Source in KGraphicSources),
        ],
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert Process.returncode == 0, Process.stderr
    assert Process.stdout.count("decoded to") == len(KGraphicSources), Process.stdout
    assert "error" not in Process.stdout, Process.stdout
