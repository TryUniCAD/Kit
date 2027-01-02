# Sketch operand codes are class tags

A sketch dimension names its operand with a code such as `80ae`, followed by a slot. The code is not a relation kind. It is the archive tag of the handle class, and its number depends on how many classes the stream has already declared.

The same radius operand, an `sgArcHandle` at slot 0, has these codes in the measured saves:

| Recipe | Code |
| --- | --- |
| `centerpoint-arc`, `dim-radius` | `80ae` |
| `tangent-arc` | `80b1` |
| `sk-fillet` | `80c0` |

Do not add a table of codes. Resolve the tag through the class map of the same save, then use the handle class and slot.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedReaderStops.md) for the evidence and limits.
