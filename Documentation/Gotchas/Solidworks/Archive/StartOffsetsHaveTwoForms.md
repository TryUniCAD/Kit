# An extrusion start offset has two stored forms

The start condition `moFromEndSpec_c` begins with a kind word, and the kind decides what follows.

| Kind | What follows |
| --- | --- |
| 0 | nothing |
| 1, 2 | one reference |
| 3, 5 | a display dimension and a direction word |
| 4 | a bare 64-bit size and a direction word |

Do not expect a dimension for every offset. Kind 4 keeps only the number. The loader knows no other kind, so any other value must stop the reader.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedFeatureTools.md) for the evidence and limits.
