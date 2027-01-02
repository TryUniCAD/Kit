# Preparing two principal revolutions with the shared archive layouts

The internal [preparation call](../../../../src/convert/adapters/solidworks/Core/Preparation/Revolve/PrepareRevolve.py) builds a candidate in memory. Give `PrepareRevolve` an authored document, target, creation epoch and `WriteOptions`. For a stream, supply the final self path as `final_destination`. The two [disclosed requests](../../../../re/solidworks/v2026/corpus/revolve/MeasuredPrincipal01) use the [inspection destinations](../../../Gotchas/Conversion/Solidworks/Archive/Headers/RevolveRequestLocator.md). Set at most one of `solidworks_classic_deflate` and `solidworks_quick_deflate` to true. The result contains the ordered logical streams and complete file bytes. The target stays untouched.

One independent rectangular sketch lies to the right of its selected ascending construction line. Four horizontal or vertical relations belong to the perimeter. The active configuration contains a single new body with one positive driving angle in radians, below a full turn. The model-space axis and the signed Right or Top basis determine which direction the feature turns. A mismatched selection, displaced axis, added material or second end cannot be represented here.

The [field table](../../../../src/convert/adapters/solidworks/Archive/Bodies/Layouts/Resolved/Saved/Solids/RevolveFields.py) supplies the angular feature and end records. Both directions share the same line reference and sketch handle layouts. The saved-document branch refuses these two new classes until independently qualified. This change leaves public read and write registration, receipt validation, thin features and other end modes outside the preparation path.

## Evidence

[Preparation at `5c4f3e61c99a`](https://github.com/TryUniCAD/Kit/commit/5c4f3e61c99a3e5c9c7f12500c9afed3eda134f7) used Kit on Windows, Python 3.13.0 and zlib 1.3.1. The input package contained the SDK, two neutral documents with writer events and the inspection job. The generator used the job only for the plane and final path. No SOLIDWORKS process ran. The [four outputs](../../../../re/solidworks/measurements/2026/SharedPrincipalPreparation01.json) were compared afterwards with the [measurement digests](../../../../re/solidworks/measurements/2026/SdkPrincipalRevolveMeasuredPublication01.json) and [native observations](../../../../re/solidworks/measurements/2026/SdkPrincipalRevolveMacNative01.json) from [#244 at `f7e5cf5984`](https://github.com/TryUniCAD/Kit/blob/f7e5cf5984ea518df7e50d0af8a24d3e721d9bb0/re/solidworks/records/MeasuredPrincipalRevolvePublication2026.md).

| Authored case | Classic bytes | Classic SHA-256 | Quick bytes | Matching streams per encoder |
| --- | ---: | --- | ---: | ---: |
| Right, forward 75° | 8,174 | `dfbefdfc55e8b2354f277a2bfa0192874fb40792f75124596250c11bc26812a7` | 9,460 | 10/10 |
| Top, reverse 169° | 8,174 | `08c42819d33e9796c3090e06daa82025a483796161e37546911d78e715d4f864` | 9,463 | 10/10 |

Both classic files match their previously measured digests. Both quick files require their own measurement. The [integration cases](../../../../tests/Convert/Solidworks/SharedRevolve) check both encoders and reject invalid profile, axis, owner, operation, direction and angle edits. Shared candidate execution is pending.

The two requests were already disclosed in #244. Reusing them demonstrates compatibility only. All 60 reserved saves remain outside this work. The [coverage table](../../../Reference/Research/SolidworksWriterCoverage.md#features-left-out) retains its exclusions for original saves and broader publication.

[Opening collection](https://github.com/TryUniCAD/Kit/actions/runs/53195074396/job/164729169694) stopped on a duplicate test module name. The repaired cases use unique module names and keep auxiliary assertions out of pytest discovery. The [declaration check](https://github.com/TryUniCAD/Kit/actions/runs/53195074358/job/164729115238) also required the three related class names to be grouped separately. Neither repair changes the field contents.

## Round-trip guard

Require exact agreement between the destination stem and the authored revolution name before preparing either principal support. [Details](../../../Gotchas/Conversion/Solidworks/Archive/Headers/RevolveSelfNameCase.md). Shared execution of the new cases is pending.
