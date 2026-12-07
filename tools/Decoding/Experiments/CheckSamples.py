# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


# held evidence must represent new experiments rather than renamed training rows
def CheckSamples(Training, Holdout):
    Idents = [Sample[0] for Sample in Training + Holdout]
    if len(set(Idents)) != len(Idents) or len(Training) < 3 or not Holdout:
        raise ValueError("need three training samples and disjoint nonempty holdout")
    TrainingPoints = {
        tuple(sorted(Values.items())) for Ident, Values, Output in Training
    }
    if any(
        tuple(sorted(Values.items())) in TrainingPoints
        for Ident, Values, Output in Holdout
    ):
        raise ValueError("holdout inputs duplicate training inputs")
