# Manager appearance training observations

Research owner Codex, gaps `1b09df1890c75634`, `d7a6c1fec2df4525` and
`d03902e7aea690d4`. Reader `4e408c4ebe49f6057fd63ee7dd2276daee17b94b`.
Two related flat-pattern training saves contain a single appearance row
in `Contents/CMgr` at `moPartConfiguration_c.fca8[0]`.

| Part SHA-256 | Body end | Manager end |
| --- | --- | --- |
| `0bdd28410600b31e3ff90ee3a7489883b037351f8bf967f36969c20e35088f24` | 2485 | 2824 |
| `02f01917dafd2fbf33930d4462ab3df2aacfb4d8ad479cb301052feafdc825af` | 2801 | 3140 |

Both body tags begin at 1964. The body, unit and face occupy map slots
13, 15 and 17. The unit spans [1987, 2013). Its base reference at 2010
decodes to null, and the extension flag at 2012 is zero. The enclosing
row returns with state zero and null visibility. Both manager walks finish
after two [sheet-metal pairs](ManagerPairReplay.md). The trial configuration
still encounters a length parameter and the resolved walk stops at 2203.

On the same module hash as the pair study, static PE inspection with
pefile 2024.8.26 and Capstone 5.0.7 placed the unit serializer at preferred
address 0x4bff9010. It calls the base at 0x4bfea190 before the derived
logic. One base load path reads an object reference, and one unit load
path reads a byte before an optional external object. REA 6.7.0 reported
the Windows provider unavailable. These observations cannot establish
the exact version and condition branches taken by the saves. Keep this
diagnostic separate from production and from blind acceptance.
