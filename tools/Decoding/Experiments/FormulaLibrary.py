# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from itertools import combinations
from tools.Decoding.Experiments.ExactValues import ExactValue


# a fixed bounded grammar prevents sample specific expressions from overfitting
def GenerateForms(Inputs, Target, Scales, Offsets):
    for First in sorted(Inputs):
        if Inputs[First].Units == Target.Units:
            yield {"kind": "identity", "inputs": [First], "scale": "1", "offset": "0"}
        for Scale in Scales:
            if Scale["from"] != Inputs[First].Units or Scale["to"] != Target.Units:
                continue
            Factor = ExactValue(Scale["factor"])
            if not Factor:
                raise ValueError("zero unit scale")
            for Offset in Offsets:
                yield {
                    "kind": "affine",
                    "inputs": [First],
                    "scale": str(Factor),
                    "offset": str(ExactValue(Offset)),
                }
    for First, Second in combinations(sorted(Inputs), 2):
        if Inputs[First].Units == Inputs[Second].Units == Target.Units:
            yield {"kind": "sum", "inputs": [First, Second]}
        Product = "*".join(sorted([Inputs[First].Units, Inputs[Second].Units]))
        if Product == Target.Units:
            yield {"kind": "product", "inputs": [First, Second]}
