# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from json import loads

from Records import digest


# repair exports and incomplete reads still depend on full roster custody
def JobScope(Ranking, Sources, Decision):
    Roster = Ranking["reviewed_roster_sha256"]
    Broad = dict(reviewed_roster_sha256=Roster)
    if Decision in ("investigate_reader", "repair_tool") or not Sources:
        return Broad
    Matches = {}
    for Source in Sources:
        Part = Ranking.get("parts", {}).get(Source, {})
        Scope = Part.get("rule_dependencies", {})
        if (
            not Part.get("strict")
            or "rules" not in Scope
            or "reviewed_fields" not in Part
        ):
            return Broad
        Matches[Source] = digest(Scope["rules"])
    return dict(reviewed_dependencies=digest(Matches))


# a worker invalidated during settlement needs a bounded retry under current custody
def StaleReview(Ledger, Item, Status):
    if (
        Status["state"] != "waiting_evidence"
        or "reviewed_dependencies" not in Item["identity"]
    ):
        return False
    if Status["reason"] not in (
        "result invalidated: the reviewed rule roster changed during intake",
        "result invalidated: selection, ranking, reader or settings changed during the attempt",
    ):
        return False
    Session = Ledger.db.execute(
        "SELECT pin FROM gap_sessions WHERE job=? AND phase='published'", (Item["id"],)
    ).fetchone()
    if not Session:
        return False
    Previous = loads(Session["pin"]).get("reviewed_roster_sha256")
    return bool(Previous and Previous != Item["pins"]["reviewed_roster_sha256"])
