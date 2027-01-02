# Check Fusion offset and hole refusals

The strict reader recognizes offset and hole histories before the generic extrusion check.
The [rectangle check](../../../../../src/convert/adapters/Fusion/Native/Moves/CheckMoveSketch.py) now names the selected operation when the sketch lacks the required constraints or has an unsupported plane normal.
The source checks still require one coincidence and two driving dimensions.

## Reproduce the result

Run the [pinned reader and census](../../../../Reference/Research/FusionResearchReader.md#per-file-outcome-evidence).
Use the source revision `74a0bc353421c25f7a6c539897baadf593a05766` recorded in the manifest.
The [transition file](../../../../../re/automation/FusionDiagnosticTransitions.json) retains each complete pair of source identities, modes and diagnostics.

| Pinned inputs                 | Count | First failed check                                        |
| ----------------------------- | ----: | --------------------------------------------------------- |
| Face offsets                  |     4 | The seed sketch has no constraints or driving dimensions. |
| Holes on the extrusion        |    10 | The seed sketch has no constraints or driving dimensions. |
| Holes placed by sketch points |     2 | A second sketch precedes the hole.                        |

At `d1672503d2ac386fc726f7febe955a0872a0b208`, the shared sketch check labeled fourteen of these failures as Move operations.
At `7c1ac5ddca311357239be8c494816d815616249d`, the source graphs verified all sixteen histories and the operation names matched the selected readers.
All sixteen files retained their original hashes, Git blobs and partial read mode.

## Verification

At `fe4d23de4f0cb3fe10cedc063159ca0cc4df5910` both [corpus process checks](../../../../../tests/Research/FusionReaderCorpusTests.py) passed.
A separate run passed 172 archive, SDK and CLI cases for holes, offsets, Move and Scale.
The 714 inputs produced 22 strict reads, 675 partial reads and 17 refusals.
The comparison matched all 20 earlier diagnostic changes and the 16 new ones with zero other differences.
The process also rejected modified source hashes, unexpected reasons and strict promotions for a representative input from each row.
The historical outcome baseline and comparison command remain unchanged.
These results establish no native acceptance or wider profile coverage.
