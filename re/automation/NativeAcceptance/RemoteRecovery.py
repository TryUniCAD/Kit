# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from NativeAcceptance.Records import ReadJson


# interrupted sessions must be recovered before any new request for the same application
def CheckRecovery(root, application):
    for request in root.glob("*/Request.json"):
        if ReadJson(request).get("application") != application:
            continue
        state = request.with_name("State.json")
        record = ReadJson(state) if state.exists() else {}
        if record.get("state") != "recorded" or not isinstance(
            record.get("artifacts"), dict
        ):
            raise ValueError(
                "interrupted native run requires owner recovery before another application session"
            )
