# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from fractions import Fraction
from typing import Literal

from tools.Decoding.Experiments.ExactValues import ExactValue


# encoded evidence must match the declared byte width and integer representation
def DecodeField(
    Record: dict[str, object],
    Width: int,
    Endian: Literal["little", "big"],
    Signed: bool,
) -> Fraction:
    HexText = Record["hex"]
    if not isinstance(HexText, str):
        raise ValueError("hex must be text")
    Payload = bytes.fromhex(HexText)
    if len(Payload) * 8 != Width:
        raise ValueError("byte width mismatch")
    return ExactValue(int.from_bytes(Payload, Endian, signed=Signed))
