# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from hashlib import sha256
from json import dumps


from tools.Decoding.Structure.MatchChoices import ReadShape
from tools.Decoding.Structure.ValidateGraph import ReadOwner, ReadRefs


# cyclic neighborhoods need bounded identity independent structural fingerprints
def GraphColors(Lookup: dict[str, dict[str, object]]) -> dict[str, str]:
    Colors = {Ident: dumps(ReadShape(Record)) for Ident, Record in Lookup.items()}
    IncomingRefs: dict[str, list[str]] = {Ident: [] for Ident in Lookup}
    for Ident, Record in Lookup.items():
        for Target in ReadRefs(Record):
            IncomingRefs[Target].append(Ident)
    for _ in range(4):
        NextColors: dict[str, str] = {}
        for Ident, Record in Lookup.items():
            Owner = ReadOwner(Record)
            Incoming = sorted(Colors[Other] for Other in IncomingRefs[Ident])
            Payload = [
                Colors[Ident],
                Colors.get(Owner) if Owner is not None else None,
                sorted(Colors[Target] for Target in ReadRefs(Record)),
                Incoming,
            ]
            NextColors[Ident] = sha256(dumps(Payload).encode()).hexdigest()
        Colors = NextColors
    return Colors
