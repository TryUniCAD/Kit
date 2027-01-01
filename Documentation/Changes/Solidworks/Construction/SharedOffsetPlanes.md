# A circular boss on an offset plane

The internal [candidate builder](../../../../src/convert/adapters/solidworks/Core/Preparation/OffsetPlane/PrepareOffPart.py) accepts a single forward blind circular boss on a plane parallel to Front, Top or Right. The offset is measured along the principal normal. Reversing it moves the profile to the other side without reversing the normal or the extrusion.

## Usage

Load one of the [nine authored documents](../../../../re/solidworks/v2026/corpus/planes/GeneratedOffset01) with `CadDocument.from_json`. Call `PrepareOffPart(document, BytesIO(), 1798809600, options)` with a `WriteOptions` mapping containing `final_destination` and either `solidworks_classic_deflate` or `solidworks_quick_deflate` set to true. Use the final Windows path from the [case helper](../../../../tests/Convert/Solidworks/SharedOffset/ReadOffsetCase.py). Preparation returns a `PartCandidate` and leaves the target untouched.

The [reference feature](../../../../src/convert/adapters/solidworks/Core/Preparation/OffsetPlane/ReadOffIntent.py) defines the signed distance. Its own D1 is positive in the same unit, metres or millimetres. When changing the offset, keep the translated support frame, the signed definition and the D1 magnitude consistent. The circle must stay centred in that local frame. The principal plane, offset, sketch and extrusion must belong to the same part and configuration.

## Identifiers

The [plane constructor](../../../../src/convert/adapters/solidworks/Archive/Construction/OffsetPlane/MakeOffsetMut.py) retains the registered principal datum. It [allocates the distance dimension](../../../../src/convert/adapters/solidworks/Archive/Construction/OffsetPlane/MakeOffsetDim.py) before allocating the new plane. The sketch [references the resulting plane](../../../../src/convert/adapters/solidworks/Archive/Construction/OffsetPlane/MakeOffsetSup.py) with a local component reference. The inverse frame carries the negative of the signed translation. See [display ownership](../../../Gotchas/Conversion/Solidworks/Archive/Metadata/OffsetDisplayOwners.md) for the distinction between construction and stored links.

## Evidence

The [Windows SDK receipt](../../../../re/solidworks/measurements/2026/SharedOffsetPlanes01.json) at [`2144cc22496e`](https://github.com/TryUniCAD/Kit/commit/2144cc22496eca2bce3ed2c3e3e9298369b01820) records two runs on Python 3.13.0 with zlib 1.3.1. All 18 archive digests repeated. Each candidate had ten streams. Reopening its typed records recovered the principal plane, the local part, the distance and the selected datum in both encodings.

| Principal plane | Initial offset in mm | Edited offset in mm | Opposite side in mm |
| --- | ---: | ---: | ---: |
| Front | 13.79 | 24.53 | −13.79 |
| Top | −27.13 | −14.71 | 27.13 |
| Right | 19.37 | 31.63 | −19.37 |

The [shared suite](../../../../tests/Convert/Solidworks/SharedOffset) checks both encodings, the driver chain, support selection and refusals. Candidate execution is pending.

The [earlier design work](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/AggregateOffsetDatumDelivery2026.md) and [native comparisons](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/measurements/2026/ReferencePlaneBlindMethod01.json) supply the three disclosed design families. None of the 18 new hashes matches those earlier measured files. Both reserved requests remain closed. No fresh native session, public part writer, original-save semantics, or feature-family qualification is claimed. A [separate solid reader](../Inspection/Parts/Curves/PrincipalOffsetSolids.md) now covers the generated designs. See [the writer table](../../../Reference/Research/SolidworksWriterCoverage.md#ranked-table).
