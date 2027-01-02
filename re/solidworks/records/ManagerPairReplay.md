# Configuration manager pair boundaries

Research owner Codex, training gap `1b09df1890c75634`. The open question
is whether typed setup can advance without guessing the class of a sketch.

## Loader observation

For sldmodu.dll SHA-256
`6f26b03cdb38a84eaa467c96610f155f03bbb389f947ecc2427da3b28b641a94`,
the preferred image base is `0x4a960000`. Resolve the
`moSMAndFPFeatIdPair` RTTI descriptor, its zero-offset complete-object
locator and the following virtual table at `0x4cf72c00`. Slot 5 points
to `0x4bff81d0`. Static inspection with pefile 2024.8.26 and Capstone
5.0.7 showed the archive mode test and three signed Windows long reads
at member offsets 8, 12 and 16. The store path has corresponding writes.
REA 6.7.0 reported no available PE address provider. The static observation
is specific to this module and does not assign feature semantics.

## Training replay

Reader `4e408c4ebe49f6057fd63ee7dd2276daee17b94b`, archive format 4,
generation 19000, stream `Contents/CMgr`, root array `f660`.

| Source SHA-256 | Pair span including tag | Manager end |
| --- | --- | --- |
| `d4cdc8687aef8a7b6d8d97c7b80a6711b299fe104b865a8820590c96f0da9c92` | [2157, 2194) | 2280 |
| `1091b27db050bfd1122aeca77f548e3dda7b03e606336c3f0075b6bda472876c` | [2473, 2510) | 2596 |

Both saves use slot 19 and key 101. Their 12-byte payloads contain
101, 40 and 49 in order. Both trial walks completed eight matching roots.
The configuration stopped at `moLengthParameter_c` and the resolved walk
stopped at `moCutListFolder_c` at 2203. Keep the affected class references
unresolved. Both saves belong to one training lineage. An independent
contrast, verified field domains and unseen cases are still required.
