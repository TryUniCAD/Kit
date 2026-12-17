# Closed profile distance references

The offline comparison starts at reader revision
`38afb74a47cc7e679ac7cf62ca09ed820095763f` and uses the 58 parts in
`D:/Cg27A/UnifiedProxies01/Documents.json`. The input blobs come from the
pinned manifest. The comparison runs the adapter sketch projection before and
after admitting profile line entities to the existing counted distance
resolver. It checks that every changed constraint previously had no references
and differs only by its two ordered references.

| Source part | Sketch / parameter | Scalar offset | Ordered handle offsets | Ordered line slots | Ordered line offsets | Gap (mm) |
|---|---|---:|---|---|---|---:|
| ARBOL DE LEVAS DE ESCAPE_DERECHO | 182 / D2 | 180536 | 180579, 180591 | 2, 4 | 178823, 179007 | 6 |
| BLOQUE V8 | 605 / D1 | 586278 | 586321, 586333 | 2, 4 | 584680, 584864 | 100 |
| RESORTE DE VÁLVULA | 103 / D1 | 113920 | 113963, 113975 | 2, 4 | 112493, 112677 | 3 |
| TAPA DE CULATA DERECHO | 79 / D1 | 59707 | 59750, 59762 | 0, 4 | 57943, 59071 | 21.4 |
| TAPA DE CULATA IZQUIERDO | 75 / D1 | 57492 | 57535, 57547 | 2, 5 | 56014, 56672 | 19.08 |

Offsets address decompressed resolved feature streams. The existing parallel
distance reader establishes the line handle class from the saved declaration,
reads the counted line table and selects both operands by their saved slots.
The previously withheld pairs have at least one source line represented only
by a closed profile edge. The neutral resolver joins each native line offset to
a unique single-span line entity and requires both endpoints to agree with the
same signed gap. The profile lookup does not materialize geometry.

The corpus started with 729 unbound distance rules. It had 290 recorded
two-handle rules, 214 rules with one decoded handle, and 225 with none. The
five bindings leave 724 unbound. The 214 one-handle records carry a second
extended handle with entity index `-2`. This alone does not identify a
second operand. In ARBOL DE LEVAS DE ESCAPE_IZQUIERDO sketch 240 D2 and
SOPORTE DE RODAMIENTO PARA LA BANDA sketch 73 D2, directly declared
`sgPntLineDist` records carry 7.6 and 18 mm. Their typed point and line
slots instead measure 3.8 and 9 mm. These cases are held for mode decoding.
No native CAD runtime was used.
