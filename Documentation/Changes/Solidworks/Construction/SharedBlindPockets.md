# Blind circular pockets on a rectangular boss

## Preparing a candidate

The internal [PreparePocket](../../../../src/convert/adapters/solidworks/Core/Preparation/Pockets/PreparePocket.py) entry takes a neutral document, target, save epoch and optional write options.
Use a single active millimetre configuration with two sketches on the Front Plane.
Create an axis-aligned rectangular boss and use it as the sole input of the circular cut.
Name the solid for the boss and identify the cut as its final feature.
Each extrusion has its own D1 length.
Keep the circle clear of all four sides and the pocket shallower than the stock.
Choose either a fixed centre with a millimetre radius or diameter driver, or an unconstrained circle.
Check [wall clearance and radial size](../../../Gotchas/Conversion/Solidworks/Readers/StockBodies/BlindPocketRounding.md) before and after conversion to metres.

Supply an absolute Windows destination whose stem matches the model name exactly.
For a stream, supply that path in `final_destination`.
Select at most one of `solidworks_classic_deflate` and `solidworks_quick_deflate`.
Inspect the returned part candidate and its `CutValue` without modifying the target.
The [input constructors](../../../../tests/Convert/Solidworks/PocketWriting/MakePocketDoc.py) show all three modes.

Both profiles use the same component and plane.
The writer allocates the boss and its depth first, then the circle, cut and second depth.
The cut starts at the [sketch face](../../../Gotchas/Conversion/Solidworks/Readers/StockBodies/BlindPocketStartsAtSketch.md).
Its native reverse flag and its neutral travel use different conventions.

## Evidence

[Windows SDK readbacks](../../../../re/solidworks/measurements/2026/SharedPocketBosses01.json) at `34d31ed7f0a9042d993e313fd91fc7ca07e815aa` record the input and archive digests, typed owners, geometry points, displayed lengths and ten decoded stream digests per file.
The twelve archives match the same designs at `9eeb6bebbfcebb25d5848aee82f4a1d81d3a9f72` byte for byte after tightening the input checks.
The save epoch was 1794700000. Python 3.14.6 used zlib-ng 1.3.1.
[Earlier research](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/SdkBlindPocket2026.md) supplied the three disclosed designs and the field relationships.

| Design | Circle in mm | Stock in mm | Original depth in mm | Edited depth in mm |
| --- | --- | ---: | ---: | ---: |
| SdkPocketA | Radius 5.6 | 18 | 4.2 | 6.8 |
| SdkPocketWideBeta | Diameter 6.8 | 11.7 | 2.3 | 5.3 |
| SdkPocketFree | Free radius 4.1 | 14.3 | 3.8 | 7.9 |

All six pairs of classic and quick archives decoded to identical streams.
In each mode only `Contents/Config-0-ResolvedFeatures` and `swXmlContents/KeyWords` changed when editing depth.
The boss and pocket retained distinct depth owners.
The [shared suite](../../../../tests/Convert/Solidworks/PocketWriting/) covers preparation, readback and invalid requests.

## Limits

This is offline candidate construction for [rank 15](../../../Reference/Research/SolidworksWriterCoverage.md).
It does not publish an unmeasured part, reconstruct a solid or qualify vendor saves.
Other planes, end conditions, selected bodies, additional features and general boolean operations remain outside this path.
The earlier measurements do not transfer to these archives.
Held-out designs and SOLIDWORKS open, edit, rebuild, save and fresh reopen still need independent evidence.
