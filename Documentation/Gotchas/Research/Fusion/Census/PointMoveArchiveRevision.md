# The point-to-position archive differs at the corpus revision

The same path can identify different Fusion saves in the working tree and the pinned corpus.
The [point-based Move comparison](../../../../Changes/Ci/Testing/Refusals/TrackingMoveDiagnostics.md) exposed this difference for `re/Fusion/Study/movemodes-34cba3ced135/point_to_position.f3d`.

| Revision                                          | Git blob                                   |
| ------------------------------------------------- | ------------------------------------------ |
| Corpus `74a0bc353421c25f7a6c539897baadf593a05766` | `d3b5b6b12115e81e429c431df2c8fb10f8f14a4f` |
| Reader `71daa16a8dea2a208e8aec863294058ea8833f5b` | `7f4237d8f24f364aa5f0bcfed950fd3f56c8ecb8` |

Use the [pinned reader](../../../../../re/automation/FusionReader.py) with the manifest path.
For independent inspection, read the Git blob at the manifest's source revision.
Verify both its Git identity and SHA-256 against the [manifest](../../../../../re/automation/Corpus.json) before comparing the history and refusal.
