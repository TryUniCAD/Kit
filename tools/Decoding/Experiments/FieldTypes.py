# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from tools.Decoding.Experiments.ExactValues import ExactValue


# explicit field contracts prevent accidental reinterpretation of evidence
class FieldType:

    # invalid representations must fail before hypotheses can be tested
    def __init__(Instance, Record):
        Instance.Width = Record["width"]
        Instance.Signed = Record["signed"]
        Instance.Endian = Record["endian"]
        Instance.Units = Record["unit"]
        if type(Instance.Width) is not int or Instance.Width not in (8, 16, 32, 64):
            raise ValueError("width must be 8 16 32 or 64")
        if type(Instance.Signed) is not bool or Instance.Endian not in (
            "little",
            "big",
        ):
            raise ValueError("invalid signedness or endian")
        if not isinstance(Instance.Units, str) or not Instance.Units:
            raise ValueError("unit must be nonempty")

    # overflow and fractional integers cannot explain a typed integer field
    def IsValid(Instance, Value):
        Lower = -(2 ** (Instance.Width - 1)) if Instance.Signed else 0
        Upper = 2 ** (Instance.Width - int(Instance.Signed))
        return Value.denominator == 1 and Lower <= Value < Upper

    # byte evidence must use the declared representation rather than host defaults
    def DecodeValue(Instance, Value):
        if isinstance(Value, dict):
            Payload = bytes.fromhex(Value["hex"])
            if len(Payload) * 8 != Instance.Width:
                raise ValueError("byte width mismatch")
            Result = ExactValue(
                int.from_bytes(Payload, Instance.Endian, signed=Instance.Signed)
            )
        else:
            Result = ExactValue(Value)
        if not Instance.IsValid(Result):
            raise ValueError("value outside field type")
        return Result
