# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
from hashlib import sha256 as HashBytes
from io import BytesIO as ByteBuffer
from json import dumps as EncodeJson
from pathlib import Path as FilePath
from subprocess import run as RunProcess
from tarfile import open as OpenArchive

# accepted baseline bytes must come from pinned git objects rather than a mutable neighboring checkout
KBaselineRev = "024a053702ec3cbeb8a2f10a6baa28fef8f81148"


# source transport and sdk comparison must agree on every baseline byte before claiming a repair
def StageBaseline(RepoRoot: FilePath, TargetRoot: FilePath) -> None:
    ArchiveBytes = RunProcess(
        [
            "git",
            "archive",
            "--format=tar",
            KBaselineRev,
            "--",
            "src",
            "re/automation",
            "pyproject.toml",
            "uv.lock",
        ],
        cwd=RepoRoot,
        capture_output=True,
        check=True,
        timeout=60,
    ).stdout
    TargetRoot.mkdir()
    with OpenArchive(fileobj=ByteBuffer(ArchiveBytes), mode="r:") as SourceTar:
        SourceTar.extractall(TargetRoot, filter="data")
    SourceFiles = {
        SourcePath.relative_to(TargetRoot)
        .as_posix(): HashBytes(SourcePath.read_bytes())
        .hexdigest()
        for SourcePath in TargetRoot.rglob("*")
        if SourcePath.is_file()
    }
    _ = (TargetRoot / ".SdkBaseline.json").write_text(
        EncodeJson(
            {
                "revision": KBaselineRev,
                "archive_sha256": HashBytes(ArchiveBytes).hexdigest(),
                "files": SourceFiles,
            }
        ),
        encoding="utf-8",
    )
