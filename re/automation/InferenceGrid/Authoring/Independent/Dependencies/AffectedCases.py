# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from collections import defaultdict


# retain both successful dependencies and unmatched record classes for future rule investigations
def AffectedCases(Ranking):
    Applied = defaultdict(list)
    Unresolved = defaultdict(set)
    Unknown = set(Ranking["unavailable"])
    Diagnostics = {Entry["gap"]: Entry for Entry in Ranking["ranked"]}
    for Digest, Part in Ranking["parts"].items():
        Scope = Part.get("rule_dependencies", {})
        if not Part["strict"] or "rules" not in Scope:
            Unknown.add(Digest)
        for Identity in sorted(
            {
                Field["knowledge_sha256"]
                for Field in Part.get("reviewed_fields", {}).get("fields", [])
            }
        ):
            Applied[Identity].append(Digest)
        Source = Scope.get("source", {})
        Known = {
            str(Record["object_id"])
            for Record in Source.get("records", [])
            if Record.get("native_class") and Record.get("schemas")
        }
        for GapId in Part["gaps"]:
            Gap = Diagnostics[GapId]
            Owner = (Gap.get("owner") or {}).get("native_class")
            Objects = Gap["sources"][Digest].get("objects", [])
            Records = [
                (Record.get("native_class") or Owner, Schema)
                for Record in Source.get("records", [])
                if str(Record.get("object_id")) in Objects
                for Schema in Record.get("schemas", [])
            ]
            if not Objects or set(Objects) - Known:
                Unknown.add(Digest)
                Records.append((Owner, None))
            for NativeClass, Schema in Records:
                Unresolved[
                    (
                        Scope.get("format", "solidworks.sldprt"),
                        Source.get("container_version"),
                        Source.get("generation"),
                        NativeClass,
                        Schema,
                        Gap["category"],
                    )
                ].add(Digest)
    return dict(
        successful=Applied,
        unknown=sorted(Unknown),
        unresolved=[
            dict(
                format=Format,
                container_version=Version,
                generation=Generation,
                native_class=NativeClass,
                schema=Schema,
                category=Category,
                sources=sorted(Sources),
            )
            for (
                Format,
                Version,
                Generation,
                NativeClass,
                Schema,
                Category,
            ), Sources in sorted(Unresolved.items(), key=lambda Entry: str(Entry[0]))
        ],
    )
