# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


from tools.Decoding.Experiments.FormulaTypes import KSample


# held evidence must represent new experiments rather than renamed training rows
def CheckSamples(Training: list[KSample], Holdout: list[KSample]) -> None:
    Idents = [SampleRow[0] for SampleRow in Training + Holdout]
    if len(set(Idents)) != len(Idents) or len(Training) < 3 or not Holdout:
        raise ValueError("need three training samples and disjoint nonempty holdout")
    TrainingPoints = {tuple(sorted(Values.items())) for _, Values, _ in Training}
    if any(tuple(sorted(Values.items())) in TrainingPoints for _, Values, _ in Holdout):
        raise ValueError("holdout inputs duplicate training inputs")
