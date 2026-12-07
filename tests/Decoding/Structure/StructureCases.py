# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


# compact explicit records keep structural assertions independent from storage formats
def MakeRecord(Ident, ClassName="Node", Owner=None, Refers=None):
    return {
        "id": Ident,
        "class": ClassName,
        "size": 8,
        "owner": Owner,
        "refs": Refers or [],
    }


# a parameter boundary supplies observable reproduction evidence for reducer tests
def CheckFailure(History):
    Failed = any(Record.get("params", {}).get("value", 0) >= 2 for Record in History)
    return {"failed": Failed, "signature": "threshold" if Failed else None}
