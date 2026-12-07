# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from hashlib import sha256
from json import dumps


# cyclic neighborhoods need bounded identity independent structural fingerprints
def GraphColors(Lookup):
    Colors = {
        Ident: dumps([Record["class"], Record["size"]])
        for Ident, Record in Lookup.items()
    }
    IncomingRefs = {Ident: [] for Ident in Lookup}
    for Ident, Record in Lookup.items():
        for Target in Record.get("refs", []):
            IncomingRefs[Target].append(Ident)
    for Round in range(4):
        NextColors = {}
        for Ident, Record in Lookup.items():
            Owner = Record.get("owner")
            Incoming = sorted(Colors[Other] for Other in IncomingRefs[Ident])
            Payload = [
                Colors[Ident],
                Colors.get(Owner),
                sorted(Colors[Target] for Target in Record.get("refs", [])),
                Incoming,
            ]
            NextColors[Ident] = sha256(dumps(Payload).encode()).hexdigest()
        Colors = NextColors
    return Colors
