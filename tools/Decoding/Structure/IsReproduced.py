# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from typing import cast as CastValue


# malformed predicate responses cannot masquerade as reproduction evidence
def IsReproduced(RawResult: object, Signature: str) -> bool:
    if not isinstance(RawResult, dict):
        raise ValueError("predicate must return failed boolean and failure signature")
    Result = CastValue(dict[str, object], RawResult)
    Failed = Result.get("failed")
    if type(Failed) is not bool:
        raise ValueError("predicate must return failed boolean and failure signature")
    if Failed and not isinstance(Result.get("signature"), str):
        raise ValueError("failing predicate must return a signature")
    return Failed and Result.get("signature") == Signature
