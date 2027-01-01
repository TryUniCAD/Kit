# Check point-based Move refusals after tracking recognition

The [tracking reader](../../../Research/Fusion/FusionTrackingRecordGrammar.md) recognizes `OccurrenceRecipe` in the design segment.
Two archived Moves now reach the [history guard](../../../../../src/convert/adapters/Fusion/Native/Moves/SelectMove.py).
Both remain partial. Their histories contain a second sketch and a work point between extrusion and Move.
The [capture procedure](../../../../../re/Fusion/Study/GenerateMoveModes.py) adds those features to define the destination or origin.

| File                    | Former unknown object | Construction point |
| ----------------------- | --------------------- | ------------------ |
| `point_to_point.f3d`    | 353                   | `DestinationPoint` |
| `point_to_position.f3d` | 359                   | `MoveOrigin`       |

## Reproduce the comparison

Use the [corpus procedure](../../../Research/FusionReaderOutcomeCensus.md#comparison) with files from the pinned corpus revision `74a0bc353421c25f7a6c539897baadf593a05766`.
The working tree can contain a different copy of the second file.
The [transition records](../../../../../re/automation/FusionDiagnosticTransitions.json) bind each old and new reason to the same path, Git blob, SHA-256, outcome and mode.
The historical baseline and comparison command are unchanged.

## Evidence

[Queue candidate `847504281f`](https://github.com/TryUniCAD/Kit/actions/runs/52361539743/job/161955343281) reported two differences.
The complete local run on `71daa16a8dea2a208e8aec863294058ea8833f5b` reproduced both records exactly.
The pinned source graphs showed the feature sequence sketch, extrusion, sketch, work point and Move in each file.
At `ca4141c7bab38f6ffaf6ee1ea6753908c135fd43`, the [reader process](../../../../../tests/Research/FusionReaderCorpusTests.py) checked 714 files.
It reported 22 strict reads, 675 partial reads, 17 refusals, 20 exact diagnostic changes and zero other differences.
The comparison rejected altered diagnostics, source hashes and strict promotions for both Move files.
No new profile, writer or native acceptance follows from this check.
