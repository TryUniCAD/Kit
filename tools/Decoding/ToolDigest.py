# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from hashlib import sha256 as ShaDigest
from pathlib import Path as FilePath


# source fingerprints prevent stale cache reuse when local algorithm implementations change
def ToolDigest() -> str:
    RootPath = FilePath(__file__).resolve().parent
    Digest = ShaDigest()
    for SourcePath in sorted(RootPath.rglob("*.py")):
        NameBytes = SourcePath.relative_to(RootPath).as_posix().encode()
        SourceBytes = SourcePath.read_bytes()
        Digest.update(len(NameBytes).to_bytes(8, "big") + NameBytes)
        Digest.update(len(SourceBytes).to_bytes(8, "big") + SourceBytes)
    return Digest.hexdigest()
