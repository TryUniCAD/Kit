# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


# disjoint identities keep confirmation evidence unavailable during search
def ReadSamples(Records, Inputs, Target):
    Samples = []
    for Record in Records:
        Values = {
            FieldName: Field.DecodeValue(Record["inputs"][FieldName])
            for FieldName, Field in Inputs.items()
        }
        Samples.append((Record["id"], Values, Target.DecodeValue(Record["output"])))
    return Samples
