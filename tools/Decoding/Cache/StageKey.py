# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from hashlib import sha256 as ShaDigest
from json import dumps as JsonEncode

from tools.Decoding.Cache.StageSpec import StageSpec


# canonical identities prevent unrelated stages and changed tools from sharing cached results
def StageKey(StageInfo: StageSpec) -> str:
    if not all((StageInfo.StageName, StageInfo.ToolVersion, StageInfo.DecoderVersion)):
        raise ValueError("stage and tool and decoder versions must be explicit")
    KeyData = {
        "schema": 1,
        "stage": StageInfo.StageName,
        "tool": StageInfo.ToolVersion,
        "decoder": StageInfo.DecoderVersion,
        "settings": StageInfo.Settings,
        "sources": [ShaDigest(Value).hexdigest() for Value in StageInfo.Sources],
        "dependencies": [
            ShaDigest(Value).hexdigest() for Value in StageInfo.Dependencies
        ],
    }
    return ShaDigest(
        JsonEncode(
            KeyData, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
    ).hexdigest()
