from pathlib import Path as FilePath
from subprocess import run as RunProcess

from tests.CliResearch.ResearchRoot import ReadHead, ResearchRoot


# drift must never mutate the checkout that other integration processes are reading
def PrivateRoot(TmpPath: FilePath) -> FilePath:
    Checkout = TmpPath / "Checkout"
    Source = ResearchRoot()
    Shared = RunProcess(
        ("git", "rev-parse", "--path-format=absolute", "--git-common-dir"),
        cwd=Source,
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )
    Objects = FilePath(Shared.stdout.strip()) / "objects"
    _ = RunProcess(
        ("git", "init", "--quiet", str(Checkout)),
        capture_output=True,
        check=True,
        timeout=30,
    )
    _ = (Checkout / ".git/objects/info/alternates").write_text(
        Objects.as_posix() + "\n", encoding="utf-8", newline="\n"
    )
    Revision = ReadHead(Source)
    _ = RunProcess(
        ("git", "update-ref", "--no-deref", "HEAD", Revision),
        cwd=Checkout,
        capture_output=True,
        check=True,
        timeout=30,
    )
    _ = RunProcess(
        ("git", "read-tree", Revision),
        cwd=Checkout,
        capture_output=True,
        check=True,
        timeout=30,
    )
    _ = RunProcess(
        (
            "git",
            "-c",
            "core.longpaths=true",
            "checkout",
            "--",
            "src",
            "re/automation/Corpus.json",
            "re/automation/Corpus.py",
            "re/automation/Evidence.py",
            "re/automation/ReaderEvidence.py",
            "re/automation/SolidworksReader.py",
            "re/automation/SolidworksReadSession.py",
        ),
        cwd=Checkout,
        capture_output=True,
        check=True,
        timeout=90,
    )
    return Checkout
