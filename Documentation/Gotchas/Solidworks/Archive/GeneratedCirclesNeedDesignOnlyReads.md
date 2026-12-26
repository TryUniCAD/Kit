# Generated circle bosses need a design-only read

You can expect a part that Kit generated to pass the default strict read. A line-loop boss does. A circle boss does not.

A generated part has no saved Parasolid body. The reader calculates a solid only for a loop of straight lines.
For a circle, the default strict read stops with "SLDPRT contains no readable Parasolid payload".

Read the part with `include_brep=False`. The circle, its driving size and the depth are then correct.

Two authored facts still differ in the public document:

- The first boss is `join`, not `create`.
- The fixed relation on the centre is missing.

The file itself has the fixed relation, with stored code 17. Read the typed graph to check it.
`re/tooling/sw2026/CheckCircleWriter.py` does this and prints both differences.
