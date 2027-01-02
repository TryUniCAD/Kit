# Localized projected line records

The reader for the [original projected line layout](Sketch.md) already
requires an independently declared straight backup, two in-bounds point
slots, and ordered matching planar coordinates. The serialized
`Arista` label has six UTF-16LE code units. The previously supported
`Edge` label has four. Both use the same counted point table and record
layout.

Offsets below are relative to the UTF-16 string marker `ff fe ff`
or to the byte after the string, as indicated.

| Anchor | Offset | Field |
| --- | ---: | --- |
| String marker | -66 and -40 | Matching point backup class tags |
| String marker | -64 and -38 | Two little-endian XYZ coordinate triples in metres |
| String end | +27 | Two ordered little-endian u16 point table slots |

| Pinned part | Sketch ID | Marker offset in resolved features | Point slots |
| --- | ---: | ---: | --- |
| CUBIERTA DE TURBINA 1 | 645 | 346293 | 4, 6 |
| CULATA_DERECHO | 48 | 28584 | 11, 12 |
| MULTIPLE DE ADMISIÓN | 145 | 459316 | 6, 7 |
| MULTIPLE DE ESCAPE | 95 | 205418 | 2, 4 |

In the first case, the backup and counted points place the line from
(-81.732457380145, -1.17) to (-81.732457380145, 52.53) mm.
Other records with the same label include coincident slots and backups
that do not carry the matching ordered endpoint pair. A label-only
fallback would permit those records to claim unsupported geometry.

The rule corroborates saved planar geometry offline. It has no new
native acceptance or upstream association measurements.

The 58 pinned parts contributed 27 additional projected lines across
four documents. Replaying the original projected-edge challenges passed
all eleven cases. The localized challenge preserved the original line
and withheld it for eight mutations of the label, type, coordinates,
point slots, and interval.
