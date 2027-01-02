# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from importlib import import_module
from pathlib import Path
from pytest import MonkeyPatch as PatchType
from sys import path as ModulePaths
from runpy import run_path


# format isolation must preserve shared data and distinguish evidence from reading
def CheckScopes(TmpPath: Path, MonkeyPatch: PatchType) -> None:
    RootPath = Path(__file__).resolve().parents[4]
    MonkeyPatch.setattr("sys.path", [str(RootPath / "re/automation"), *ModulePaths])
    Fingerprint = import_module("FailureRecovery.Fingerprints").SourceFingerprint
    Changes = {
        "src/convert/adapters/Fusion/Writer.py": (),
        "src/convert/adapters/solidworks/Core/Writing/Model.py": (),
        "src/convert/Formats/Fusion/Types.json": ("fusion",),
        "src/convert/adapters/solidworks/Core/Adapter.py": ("solidworks",),
        "src/interchange/Shared.py": ("solidworks", "fusion"),
        "re/automation/ReaderEvidence.py": ("compare",),
        "re/automation/FailureRecovery/PublicDocument.py": ("solidworks", "fusion"),
    }
    for Stage in ("research_evidence", "public_decode_document"):
        for Entry in Fingerprint(RootPath, Stage)["files"]:
            if Entry["path"].startswith("src/"):
                continue
            Target = TmpPath / Entry["path"]
            Target.parent.mkdir(exist_ok=True, parents=True)
            Target.touch()
    Policy = TmpPath / "re/automation/FailureRecovery/Fingerprints.py"
    _ = Policy.write_bytes((RootPath / Policy.relative_to(TmpPath)).read_bytes())
    Fingerprint = run_path(str(Policy))["SourceFingerprint"]
    for Relative, Affected in Changes.items():
        Target = TmpPath / Relative
        Target.parent.mkdir(exist_ok=True, parents=True)
        for Scope in ("solidworks", "fusion", "compare"):
            Stage = (
                "research_evidence" if Scope == "compare" else "public_decode_document"
            )
            _ = Target.write_bytes(b"before")
            Before = Fingerprint(TmpPath, Stage, Scope)
            _ = Target.write_bytes(b"after")
            assert (Before != Fingerprint(TmpPath, Stage, Scope)) == (Scope in Affected)
