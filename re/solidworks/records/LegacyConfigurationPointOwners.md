# Legacy configuration point owners

The pinned input is `10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT`
from the V8 corpus. Its SHA-256 is `12ba4c36b4f0d5fe7d775f36f7f94a233b56d788d0fb53b84bf68d575d90e64b`.
All offsets below refer to decompressed streams. These are offline read findings.

| Stream | Offset | Witness |
|---|---:|---|
| Config-579-ResolvedFeatures | 6671 | Typed profile fields name Sketch1 and feature 63 |
| Config-579-ResolvedFeatures | 6846 | Profile sketch child is compact object reference 80 |
| Config-579 | 2528 | Typed root and unit-array walk allocates the unit-component class at slot 45 |
| Config-579 | 4170 | Relation manager begins the equation list |
| Config-579 | 4188 | Equation lhs names `D3@Sketch1` |
| Config-579 | 4514 | The lhs dimension handle allocates `sgSketch` object 80 |
| Config-579 | 4528 | The sketch starts with a count of 30 point records |
| Config-579 | 4628 / 4656 | The first point defines and reuses `sgLineHandle` class 81, corroborating the sketch's allocation |
| Config-579 | 8518 / 9136 | The point records at slots 24 and 28 carry IDs 25 and 32 |
| Config-579 | 9420 | The typed point read ends at the line count, followed by a mode-2 line |
| Config-579-ResolvedFeatures | 12992 / 30392 | The two proxies name Point25 and Point32 of Sketch1 and use slots 24 and 28 |

The generation-10000 component body has nineteen words. Its reference wrapper
ends with ten signed 32-bit words. The generation-19000 parsers retain twenty
component words and eleven wrapper tail words. The legacy density unit
explicitly owns its nested length unit before the root allocates the component
class. The relation target binds through the local part and the exact sketch
child. The point slot and ID must agree independently of proxy coordinates.

The pinned 58-part replay produced exactly two new point links. Mutations
of the root generation, unit class, equation name, sketch schema, profile
object slot, handle reuse, point count and following line mode withheld both
links. Mutations of the point ID and proxy point slot withheld only the affected
link. Every refusal retained the proxy coordinates and the independent origin
link. The pinned reader's normal entry point reports 118 unresolved fields.
Native edit propagation and conversion acceptance remain unmeasured.
