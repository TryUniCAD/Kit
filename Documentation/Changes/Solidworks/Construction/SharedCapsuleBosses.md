# Shared capsule boss preparation

B08-CapsuleBoss adds a path through the shared SOLIDWORKS 19000 part constructor for one mixed sketch. The two sides of the sketch are straight lines. Each end is a positive semicircle tangent to both sides. A blind boss extrudes the loop in the positive normal direction.

## Input and use

Call [PrepareCapsule](../../../../src/convert/adapters/solidworks/Core/Preparation/Capsules/PrepareCapsule.py) internally with a neutral `CadDocument`, a target, a Unix creation time and optional `WriteOptions`. Select one active configuration and provide an output locator with the same basename as the model. With an in-memory target set `final_destination` to an absolute Windows part path. Use either `solidworks_classic_deflate` or `solidworks_quick_deflate` to select the compressor. The return value contains the candidate bytes, logical streams and typed graph. Preparation leaves the destination untouched.

Use metres or millimetres. Place one sketch on the Front or Top Plane with a closed entity list in this order.

1. The first line runs from the first join to the second.
2. The first arc runs from the second join to the third.
3. The second line returns from the third join to the fourth.
4. The last arc closes the fourth join onto the first.

Supply both arc centres, equal radii and increasing half-turn angular intervals. Either interval can shift by a full turn without changing its direction. The single driving length D1 must agree with the forward blind extrusion. See the [neutral construction](../../../../tests/Convert/Solidworks/CapsuleWriting/MakeCapsuleDoc.py) for both support frames.

[Projection](../../../../src/convert/adapters/solidworks/Archive/Construction/Capsules/Neutral/ProjectCapsule.py) rejects inconsistent edges, dimensions, references, units and feature state. The [join checks](../../../../src/convert/adapters/solidworks/Archive/Construction/Capsules/Neutral/CheckCapsule.py) include the precision of the source coordinates when comparing directions and distances. They reject shapes whose smallest dimension cannot retain about half the floating point precision. No model coordinates are snapped or fitted.

The [sketch](../../../../src/convert/adapters/solidworks/Archive/Construction/Capsules/Sketch/MakeCapsule.py) uses six points. Each of the four joins owns one line handle and one arc handle. Each arc references its own centre. The [point indices](../../../Gotchas/Conversion/Solidworks/Readers/Sketch/CapsulePointIndices.md) differ from creation order. The part constructor verifies the actual endpoint identities before building the boss. The ordinary polygon writer and public measurement gate retain their existing restrictions.

## Evidence

At `c1fee3d8c4f1476529274a60eab950c6dab86229` the Windows SDK prepared [32 archives](../../../../re/solidworks/measurements/2026/SharedCapsuleBosses01.json) from 16 authored documents. The inputs cover two disclosed rotations and two additional placements with a 1 mm radius around a centre one metre above the local origin. Each has two depths, two unit systems and two compressor selections. The Front depth increases by 23% and the Top depth decreases by 13%.

All 32 typed readbacks recovered the six point pairs and the driving depth with zero observed difference in metres. They retained four alternating boundary links, the two centre indices, the named support, its transform and the boss reference to the sketch. All ten unpacked logical stream digests per file agreed with preparation and matched between encoders. The first 16 archive digests also matched the earlier preparation at `b3ec578f3e73bf513be0c9c9442c6e75b8708163`. The [integration cases](../../../../tests/Convert/Solidworks/CapsuleWriting) include refusals for broken sketch joins, support placement, ownership, configuration and locator mismatches. The shared suite runs on the queue candidate.

The [historical construction rules](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/CapsuleExtrusionSynthesis2026.md) and [earlier inspection](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/measurements/2026/CapsuleBossInspection01.json) describe a separate research generator. Only the disclosed geometry requests and field rules informed this work. The new shared constructor includes a self locator, standard material defaults and presentation. No earlier native result transfers to these files.

## Limits

The [strict reader](../Inspection/Parts/Curves/GeneratedCapsuleSolids.md) now recovers this subset as an ordered sketch and solid. Preparation is internal. It supplies no general slot tool, arbitrary mixed contour support, driving radius or straight length, geometric constraint preservation, public export or native qualification. SOLIDWORKS open, edit, rebuild, save and fresh reopen between controls are outstanding. No reserved payload was used. Rank 14 remains incomplete.

## Round-trip guard

Reconstruct the two arc intervals from the six stored points before emission. Choose direction from the longer span so a short translated centre line can retain its original tangent joins. [Details](../../../Gotchas/Conversion/Solidworks/Geometry/ShortCapsuleAxis.md). Shared execution of the new cases is pending.
