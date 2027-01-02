# Check Fusion mirror schema refusals

The [body mirror reader](../../../../Reference/Research/FusionMirrorBodyRead.md) checks the schema of each saved class before it projects the feature.
Fifteen pinned files contain a mirror and use older versions of the same five classes.
The [mirror check](../../../../../src/convert/adapters/Fusion/Native/Mirrors/CheckMirrTypes.py) refuses each file before checking the seed sketch.
The research reader still records a partial read.

| Design class              | Saved version | Required version |
| ------------------------- | ------------: | ---------------: |
| `BaseOccurrencePathValue` |             4 |                5 |
| `ComponentBaseInstance`   |            10 |               11 |
| `DRMatrix`                |            15 |               16 |
| `PMISettings`             |             2 |                4 |
| `Parameter`               |             9 |               10 |

## Verification

Run the [pinned reader and census](../../../../Reference/Research/FusionResearchReader.md#per-file-outcome-evidence) with the manifest at source revision `74a0bc353421c25f7a6c539897baadf593a05766`.
On `03048294ca879f88706d7504eb48610cd5cbd2fd`, all fifteen source hashes and Git blobs matched.
The ordered histories ended in `DcMirrorPattern`.
The saved class identifiers, base classes and namespaces matched the reader declarations. The five version pairs above differed in every archive.
The class table order varied. The first mismatch was `Parameter` in thirteen files and `PMISettings` in two.

At `f0dae433ab73932e81b40a4797a5b671d5aa0d83`, both [corpus checks](../../../../../tests/Research/FusionReaderCorpusTests.py) passed.
All 714 files retained their outcome and mode. The comparison matched the preceding 36 exact diagnostic changes and the 15 [mirror records](../../../../../re/automation/FusionDiagnosticTransitions.json).
No other differences remained. A separate run passed 219 archive, SDK, CLI and registry cases across the integrated stack. The process rejected altered reasons, hashes and strict promotions for a body mirror and a feature mirror.

Keep the version checks in place. Supporting older versions requires evidence for their fields and independent controls.
No native session ran and no extra profile qualified.
