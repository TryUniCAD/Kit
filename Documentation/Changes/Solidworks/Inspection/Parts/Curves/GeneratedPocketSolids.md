# Generated blind pocket solids

## Use

Pass a part produced by the [shared pocket constructor](../../../Construction/SharedBlindPockets.md) to `convert.open_document`.
For a byte buffer, pass `source_format="solidworks.sldprt"`. Set `include_brep=False` for the editable history alone.
Both modes require the same two sketches, separate D1 depth owners and the same complete ordered set of generated streams.
Strict mode rejects inconsistent scope, additional or reordered streams, or a stale depth keyword.
A present physical body takes precedence for geometry. Raw geometry extraction does not reconstruct a solid.

The rectangular boss creates one body. The second sketch is a circle on the same Front Plane.
A fixed centre keeps its radius or diameter driver. A [free circle](../../../../../Gotchas/Conversion/Solidworks/Readers/StockBodies/BlindPocketFreeRadius.md) stays unconstrained.
The cutter consumes the boss and the circle and moves along positive Z from the base. Its native `direction_code` remains one.
The depth parameters retain their typed owner, their displayed length in millimetres and their native value in metres.

The full read puts an inner loop on the lower cap and reverses the tool wall and floor.
The remaining volume is the stock volume less the removed cylinder.
The disk removed at the opening equals the new floor area, so the net area increase is the circumference times the cut depth.
The body carries its volume, surface area and bounds in `topology` and its centroid in `solidworks.body_centroid_mm`.

## Evidence

The [pocket binding review](https://github.com/TryUniCAD/Kit/pull/1017#discussion_r5122996196) identified a second option check inside the binder. Only requests that include BREP and extract raw data skip binding. The design-only mode still proves stream order when the caller sets both options inconsistently. The existing read and mutation cases exercise this combination through the SDK.

[Windows SDK readbacks](../../../../../../re/solidworks/measurements/2026/GeneratedPocketSolids01.json) at `d7d403652906601d466349571b20e3cfb14ff4ce` cover the three disclosed shapes and one depth edit for each.
The classic and quick archives matched all twelve [construction digests](../../../../../../re/solidworks/measurements/2026/SharedPocketBosses01.json).
All 24 returned JSON documents were loaded again. Each pair of read modes agreed on the recorded profiles, constraints, feature dependencies and drivers.
Each full solid had one shell, eight faces, ten loops, fourteen edges, ten vertices and twenty-eight coedges.

| Design | Original volume in mm³ | Edited volume in mm³ | Original area in mm² | Edited area in mm² |
| --- | ---: | ---: | ---: | ---: |
| SdkPocketA | 27504.215 | 27248.062 | 6129.781 | 6221.264 |
| SdkPocketWideBeta | 24186.015 | 24077.065 | 6636.055 | 6700.143 |
| SdkPocketFree | 33238.870 | 33022.349 | 7623.312 | 7728.932 |

The independent calculation from the authored dimensions matched the unrounded volume and area in each case.
Subtracting the cylindrical moment from the stock moment gave a maximum centroid component difference below 10⁻¹² mm.
[Shared integration cases](../../../../../../tests/Convert/Solidworks/PocketReading/) cover connectivity, controls, both projections and changed stream refusals.

## Limits

This read path covers one rectangular prism with a circular blind pocket on its sketch face.
There is no general boolean operation, saved-source qualification, editable return writer or change to measured publication here.
The source archive retained for provenance plays no role in regeneration.
The Windows SDK ran offline. Held-out geometry and SOLIDWORKS lifecycle acceptance remain open for [rank 15](../../../../../Reference/Research/SolidworksWriterCoverage.md).
