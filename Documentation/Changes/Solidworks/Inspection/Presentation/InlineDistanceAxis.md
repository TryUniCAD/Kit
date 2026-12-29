# Read declared point distance axes

The research part reader recognizes inline schema 1 declarations of
`sgPntPntHorDist` and `sgPntPntVertDist` directly before the dimension body.
It checks the fixed scalar layout, two compact handles, local point geometry,
metric scalar and declared projection. A compatible pair becomes
`distance_x` or `distance_y`. Inspect `native_distance_class` on the
constraint even when incompatible references were withheld. Reused
class tags remain outside this rule. Other layouts keep the previous
reader behavior.

Run this comparison from a checkout with the pinned part blobs and both
paired supervisor outputs. Supply an unused report path.

```sh
python -B re/automation/Acceptance/InlineDistance/Compare.py PREVIOUS CURRENT REPORT
```

[Verification](../../../../../re/automation/Acceptance/InlineDistance/Evidence.json)
compared 58 paired parts with reader 32033e1bae. The
[changes](../../../../../re/automation/Acceptance/InlineDistance/Changes.json)
include ten horizontal and seven vertical bindings. Eleven other declarations
lack compatible points. Nine of these previously referenced untyped or
incompatible entities. Five assemblies replayed with 65 matching component
links. The missing turbo subassembly remains held.

The source challenges cover schema, class, axis, handle index and coordinate
changes. A spot check of the first retained sample per recipe found no
eligible layout in 17 healthy samples. Two samples failed the native reopen
gate. Independent native qualification remains open.
