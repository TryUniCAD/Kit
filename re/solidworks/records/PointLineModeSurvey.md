# Point-line mode word survey

Status: partial; the meaning and ownership of the word are not established. Do not use this survey as a diameter decoding rule.

The `PointLineModeAudit.py` offline survey reads the pinned `Documents.json`, verifies each source and reader receipt/document hash, and examines only inline `sgPntLineDist` declarations in `Contents/Config-0-ResolvedFeatures`. It records the 32-bit word at scalar offset +31, the operand tokens and source and stream hashes. It does not enumerate subsequent references to the class, identify the value's semantic mode, verify operand geometry, or claim native acceptance.

For index SHA-256 `9040d38e610a0cddb7c89704f264bd05ce0cc50c8380823d70f2176a024a1e53`, the survey found 33 declarations: 27 with word 1 and six with word 41. Three parts lack the inspected stream and were recorded as skipped. Two independent executions of this exact survey produced output SHA-256 `a2fad5c09ee4cb673a7e5a2b20346981efc0b76564521c3d35d95c5adab1edf9`.

The target ARBOL sample has source SHA-256 `1dc481eb72f38b81ce497a7e79561c796780bf638c8b19682224a27b26c830f4`, stream SHA-256 `a61b2ec99d1a0a94abe565c405ed6a1b6e609cf63da4bf86e012d5f512218d98`, scalar offset 212778, word 41 and value 0.0076 m. The target SOPORTE sample has source SHA-256 `242acd15b5cd9b311b6884839e1a0d8b573ba09f8ef1c9d3abbe2694979f7aa3`, stream SHA-256 `d41e3cf79779079be409dee9c6d8ffd617855f3a8c3cb3ec321f08752d46baf0`, scalar offset 46090, word 41 and value 0.018 m. Both carry two typed operands. The working hypothesis is that word 41 may encode a diametric mode, but these observations do not prove that association. A measured one-factor control and loader trace must establish the owner, legal values and meaning before decoder promotion.

REA inspected the installed `sldmodu.dll` with SHA-256 `6f26b03cdb38a84eaa467c96610f155f03bbb389f947ecc2427da3b28b641a94`. Ghidra 12.2 was refused as unsupported; Ghidra 12.1.4 accepted the loader but the initial full-analysis search exceeded the default 330-second startup limit. A longer bounded analysis is in progress. No vendor application was launched. Existing offline geometry is not proof of mode ownership.

The PE export-name table identifies `su_CArchive` extraction and insertion operators for `sgPntLineDist` at RVAs `0x19cd820` and `0x19d04a0` respectively; its exported runtime-class descriptor is at RVA `0x2f9cf68`. These addresses are tied to the loader SHA-256 above and identify entry points only. No loader behavior has been established from the exports.
