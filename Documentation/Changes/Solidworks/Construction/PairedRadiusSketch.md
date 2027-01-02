# Two driving radii on a shared sketch centre

B08-PairedRadii adds an internal constructor for a fresh version 19000
Front Plane profile. Both circles share one fixed point. Each has a separate
seam, arc, persistent value ID, name, leader and display. The outer circle
occupies arc and value slot zero. Reversing the display order retains these
bindings through the two local handles.

## Use

Call `MakeRingPairMut` in `Archive.Construction.PairedRadii` with the sketch
name, part root, Front plane, outer and inner `CircleInput` in metres, two
`RadiusLabel` objects in outer and inner order, release target and document
allocator. Supply `DesignIntent` explicitly. Each label carries a distinct
driver name, local XY text position in metres and a signed leader selection.
Set `InnerFirst=True` to show the inner label first. Success consumes one
profile ID, two value IDs and two display indices. Rejection preserves the
original counters.

Both active radii must exceed 1e-8 m. The [translated seams](../../../Gotchas/Conversion/Solidworks/Geometry/TranslatedCircleSeams.md)
must remain distinct and represent their specified radii. The constructor
follows the [shared geometry](../../../../re/solidworks/WriterResearch/AnnularBoss/SketchGeometry.md),
[value handles](../../../../re/solidworks/WriterResearch/AnnularBoss/RadialValues.md) and
[display ordering](../../../../re/solidworks/WriterResearch/AnnularBoss/RadialPresentation.md).
It keeps the fresh solver state and empty annotation view list. A saved
view ID would need its own registered view. Exact saved display arithmetic,
other creation orders, diameter pairs, contour selection, a solid body,
part publication and native acceptance remain open.

## Evidence

At `11e725a4bcc08070c9dae34905d32251fb0acfcc`, [Windows Python 3.13.0](../../../../re/solidworks/measurements/2026/PairedRadiusProfilesClassic01.json)
and [Windows Python 3.14.6](../../../../re/solidworks/measurements/2026/PairedRadiusProfilesModern01.json)
each wrote four designs with both display orders. Each read of the header,
manager, configuration and resolved streams recovered 18 roots. The sketch
retained one fixed centre, two seam indices, two named parameters and both
display references and lengths. All 32 corresponding stream hashes agreed
between runtimes. The [shared integration suite](../../../../tests/Convert/Solidworks/Core/PairedRadii)
also covers process separation, re-emission, allocation exhaustion and refused
inputs. The Windows outputs are offline sketch evidence only.
