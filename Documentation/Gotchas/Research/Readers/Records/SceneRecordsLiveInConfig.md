# Scene records live in Config-0

## Expectation

Every feature in the tree has its record in `Contents/Config-0-ResolvedFeatures`. A tree entry with no
record there stores nothing.

## Actual behavior

The public reader gives `Lights and Cameras`, `Ambient`, `Directional` and `Exploded Views` an empty record
and no class. Their records are in `Contents/Config-0`:

| Tree entry | Class |
| --- | --- |
| Lights and Cameras | `moEnvFolder_c`, which lists its lights |
| Ambient | `moAmbientLight_c` |
| Directional | `moDirectionLight_c`, with a stored direction |
| Exploded Views | `moPrtExplViewManager_c` |

The native id in the record equals the id in the tree. Inside one stream, `moEndSpec_c` also stores a small
integer in a field of the same offset, so an id alone can match two objects.

## Workaround

Search the typed graphs of both streams. Match the id only on nodes that carry the feature fields
`f2ac` and `f344`. Do not call a tree entry empty because the reader shows no record.

[Folder record outcome](../../../../Changes/Research/Working/Offline/FolderRecordOutcome.md)
