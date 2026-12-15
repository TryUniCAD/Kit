# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


from collections.abc import Hashable
from typing import cast as CastValue

from tools.Decoding.Experiments.FieldTypes import FieldType
from tools.Decoding.Experiments.FormulaTypes import KSample


# disjoint identities keep confirmation evidence unavailable during search
def ReadSamples(
    Records: list[dict[str, object]], Inputs: dict[str, FieldType], Target: FieldType
) -> list[KSample]:
    Samples: list[KSample] = []
    for Record in Records:
        Ident = Record["id"]
        RawInputs = Record["inputs"]
        if not isinstance(Ident, Hashable) or not isinstance(RawInputs, dict):
            raise ValueError("sample identity and inputs must be valid")
        InputMap = CastValue(dict[str, object], RawInputs)
        Values = {
            FieldName: Field.DecodeValue(InputMap[FieldName])
            for FieldName, Field in Inputs.items()
        }
        Samples.append((Ident, Values, Target.DecodeValue(Record["output"])))
    return Samples
