# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from re import fullmatch


# publication needs current custody without claiming that the original execution used newer rules
def ReuseRead(Metadata, Scope, SourcePin, RosterPin):
    if not Metadata:
        return None
    Receipt = Metadata.get("reviewed_read")
    if not isinstance(Receipt, dict) or Receipt.get("source_sha256") != SourcePin:
        return None
    Original = Receipt.get("roster_sha256")
    if not isinstance(Original, str) or not fullmatch("[a-f0-9]{64}", Original):
        return None
    if "rules" not in Scope:
        return Metadata if Original == RosterPin else None
    Applied = Receipt.get("applications")
    if (
        not isinstance(Applied, list)
        or any(not isinstance(Entry, dict) for Entry in Applied)
        or [Entry.get("rule") for Entry in Applied] != Scope["rules"]
    ):
        return None
    return dict(
        Metadata,
        reviewed_read=dict(
            Receipt, execution_roster_sha256=Original, roster_sha256=RosterPin
        ),
    )
