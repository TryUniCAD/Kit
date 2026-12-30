# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from fractions import Fraction


# exact arithmetic prevents rounding from rescuing an incorrect hypothesis
def ExactValue(Value: object) -> Fraction:
    if isinstance(Value, bool) or not isinstance(Value, (int, str)):
        raise ValueError("numbers must be integers or rational strings")
    return Fraction(Value)
