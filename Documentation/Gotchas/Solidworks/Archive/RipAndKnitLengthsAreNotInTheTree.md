# Rip and knit lengths are not in the tree

The tree of a rip shows no gap, and the tree of a knitted surface shows no tolerance. Both are stored in the feature record as metres:

| Class | End of the record |
| --- | --- |
| `moRip_c` | counted body list, gap, pointer to curved rip data |
| `moSewRefSurface_c` | six 32-bit switches, tolerance, minimum gap, maximum gap |

The class tag before the body list is a reference such as `8053`. Its number depends on the save, so do not search for it.

The last feature is followed by four zero bytes that belong to the stream, not to the record. For any other feature the end of the record is not known without reading the whole record.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedLearnedValues.md) for the evidence and limits.
