# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from ReviewedRead import current
from RuleContract import CONDITIONS
from SourceConditions import mismatch, survey


# new rules must also find records which previously had no successful interpretation
def RuleIndex(Reader, Roster, Sources):
    with current(Reader, Roster) as Store:
        Rules = [
            (Entry, Store.object(Entry["knowledge_sha256"])["conditions"])
            for Entry in Roster["rules"]
        ]
    try:
        Parts = survey(Reader["root"], Sources) if Sources else []
    except (OSError, ValueError) as Error:
        Parts = [dict(reason=str(Error)[:300]) for Source in Sources]
    return {
        Digest: SelectRules(Part, Rules, Roster["sha256"])
        for (_, Digest), Part in zip(Sources, Parts, strict=True)
    }


# unknown conditions cannot prove that a new interpretation is irrelevant
def SelectRules(Part, Rules, RosterPin):
    Records = Part.get("records", [])
    if (
        "reason" in Part
        or "generation" not in Part
        or "container_version" not in Part
        or not Records
        or any(
            "native_class" not in Record or not isinstance(Record.get("schemas"), list)
            for Record in Records
        )
        or any(set(Scope) != CONDITIONS for _, Scope in Rules)
    ):
        return dict(format="solidworks.sldprt", source=Part, roster_sha256=RosterPin)
    return dict(
        format="solidworks.sldprt",
        source=Part,
        rules=[Entry for Entry, Scope in Rules if mismatch(Scope, Part) is None],
    )
