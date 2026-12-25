# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from fractions import Fraction
from typing import Literal, cast as CastValue

from tools.Decoding.Experiments.DecodeField import DecodeField

from tools.Decoding.Experiments.ExactValues import ExactValue


# explicit field contracts prevent accidental reinterpretation of evidence
class FieldType:

    # invalid representations must fail before hypotheses can be tested
    def __init__(self, Record: dict[str, object]) -> None:
        super().__init__()
        Width = Record["width"]
        Signed = Record["signed"]
        Endian = Record["endian"]
        Units = Record["unit"]
        if type(Width) is not int or Width not in (8, 16, 32, 64):
            raise ValueError("width must be 8 16 32 or 64")
        if type(Signed) is not bool or Endian not in ("little", "big"):
            raise ValueError("invalid signedness or endian")
        if not isinstance(Units, str) or not Units:
            raise ValueError("unit must be nonempty")
        self.Width: int = Width
        self.Signed: bool = Signed
        self.Endian: Literal["little", "big"] = Endian
        self.Units = Units

    # overflow and fractional integers cannot explain a typed integer field
    def IsValid(self, Value: Fraction) -> bool:
        Lower = -(2 ** (self.Width - 1)) if self.Signed else 0
        Upper = 2 ** (self.Width - int(self.Signed))
        return Value.denominator == 1 and Lower <= Value < Upper

    # byte evidence must use the declared representation rather than host defaults
    def DecodeValue(self, Value: object) -> Fraction:
        if isinstance(Value, dict):
            Result = DecodeField(
                CastValue(dict[str, object], Value),
                self.Width,
                self.Endian,
                self.Signed,
            )
        else:
            Result = ExactValue(Value)
        if not self.IsValid(Result):
            raise ValueError("value outside field type")
        return Result
