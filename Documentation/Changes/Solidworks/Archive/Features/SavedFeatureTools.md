# Saved feature tools

This change continues the [saved reader stops](SavedReaderStops.md) work. The remaining stops of the SOLIDWORKS part reader were grouped by cause. The causes that blocked the most saves now have record layouts.

## Records

The saved reader now follows:

- **Sketches:** straight and arc slots, ellipses and partial ellipses, angle and arc length sizes, and the symmetric relation with three operands
- **Starts:** extrusions that start at an offset, a reference, a plane or a face
- **Solid tools:** shell, scale, dome, draft, chamfer, fillet, combine, split, wrap, and the move, offset, rotate and delete face tools
- **Body tools:** mirror, move, copy and delete body
- **Datums:** centre of mass, and angled, coincident, middle, parallel, tangent and view planes
- **Surfaces:** planar, extruded, extended, offset, radiated and ruled surfaces, thicken, and cut by thickening
- **Identities:** the face and edge ids and the id keepers that these features store

Every record is admitted only on the saved source path at schema 1. The cold writer path keeps its refusals. The writer has no new support.

## Evidence

Field order, widths, class versions and version gates come from static analysis of the installed version 19000 loader. No SOLIDWORKS process was started.

This revision was compared with base `446cca2663` on 737 retained saves. The retained roster has 797 saves. The other 60 were left out by name: their recipe names begin with `revolve`, which this work must not open. The base was measured again on the same 737 saves, so do not compare these counts with the 797-save table in the earlier entry.

| Measure | Base | This change |
| --- | ---: | ---: |
| Saves whose typed walk completes | 332 | 627 |
| Saves that completed before and now stop | | 0 |
| Saves that stop earlier | | 0 |
| Saves whose public document changed | | 74 |

The 295 added saves, by the group of the first stop:

| Group | Saves | Complete before | Complete now |
| --- | ---: | ---: | ---: |
| Slots | 25 | 0 | 25 |
| Ellipses | 19 | 0 | 19 |
| Angle and arc length sizes, symmetric relations | 30 | 0 | 30 |
| Start offsets | 20 | 0 | 20 |
| Fillets, and chamfers from faces | 28 | 0 | 28 |
| Other chamfers | 12 | 0 | 12 |
| Shell, scale, dome, draft, combine, split and wrap | 48 | 0 | 48 |
| Move, offset, rotate and delete face | 20 | 0 | 20 |
| Mirror, move, copy and delete body | 20 | 0 | 20 |
| Planes and centre of mass | 29 | 0 | 29 |
| Surfaces and thicken | 44 | 0 | 44 |

## Public document

The reader links more sketch facts because it now finishes more sketch tables. No publishing rule changed. All differences in the 74 documents were listed:

- 74 references to `Point1@Origin` are now points. They were native `line` entries
- 16 slot widths name the end arc as a diameter. The save stores them as diameter sizes that own only that arc
- 8 radius sizes name their arc
- 74 document hashes follow from these

The new solid, surface and datum records are not in the public document.

## Altered bytes

One bit was changed at a time, in one save for each class. The first row covers the own bytes of every new record that a save stores as an object. The second covers the sketch data from the old stop to the end of the sketch.

| Bytes | Tried | Refused | Seen as a changed value | Unnoticed |
| --- | ---: | ---: | ---: | ---: |
| Feature, datum, surface and id records | 14878 | 4913 | 9965 | 0 |
| Slot, ellipse, angle, arc length and symmetric sketches | 18044 | 4483 | 13561 | 0 |

"Seen as a changed value" means that the decoded record differs. It does not mean that the reader knows the value is wrong.

## Compared values

The roster has edited saves in which the recipe set one size to a known value. Of the 80 such saves among those that stopped before, 68 now complete. All 68 hold the set value as an exact 64-bit number in their decoded records. In 60 of them, a record that the reader could not reach before holds it, or holds half of it for a slot width.

A field that holds the right value is not proof of its meaning. These sizes are native inputs, and no native measurement was compared.

## Limits

All 737 saves are exposed training evidence. This is not held-out validation, native acceptance, lossless conversion or writer support. It closes no gap. A completed walk is not a decoded part.

Most field meanings are unknown and keep their loader offsets as names. These parts rest on the loader alone, because no save holds them:

- the radius object of a face fillet, the coordinate system reference of a scale, and the face id of a draft
- fillet limits, blend bodies and body lists with entries
- the start kinds that no recipe uses

The reader refuses these cases by name:

- a surface that lists bodies stored outside its record
- a moved body with deform options or terms
- a circle reference with its own axis
- draft step face options
- unknown start kinds and unknown ellipse or slot flags

110 saves still stop:

| Cause | Saves |
| --- | ---: |
| Sheet metal records | 42 |
| Sketch circular patterns | 11 |
| Lofts | 10 |
| Sweeps | 8 |
| Feature patterns | 8 |
| Relation tools in a sketch | 6 |
| Ordinate sizes, size tolerances, splines, bounding boxes and projected planes, 3 each | 15 |
| Boundary surface, composite curve, curve through points, sketch block and converted edge, 2 each | 10 |

See the gotchas on [start offsets](../../../../Gotchas/Solidworks/Archive/StartOffsetsHaveTwoForms.md), [point slots](../../../../Gotchas/Solidworks/Archive/SketchPointSlotsWiden.md), [object arrays](../../../../Gotchas/Solidworks/Archive/ObjectArraysStoreThreeWays.md), [read order](../../../../Gotchas/Solidworks/Archive/LoaderAddressesAreNotReadOrder.md), [fillets and chamfers](../../../../Gotchas/Solidworks/Archive/FilletRecordsServeChamfers.md), [planar surfaces](../../../../Gotchas/Solidworks/Archive/PlanarSurfacesKeepIdsInTheBase.md) and [inline structs](../../../../Gotchas/Solidworks/Archive/InlineStructsCanHideBaseFields.md).
