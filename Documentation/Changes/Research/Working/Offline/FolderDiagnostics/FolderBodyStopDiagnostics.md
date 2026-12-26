# Report incomplete SOLIDWORKS folder bodies

The [offline folder probe](../../../../../../re/automation/InferenceGrid/Authoring/Independent/FolderRecords.py)
walks the configuration and resolved-feature graphs through a pinned SOLIDWORKS reader.
Put the pinned reader's `src` directory on the Python import path before importing
`FolderRecords`. Pass the source bytes to `read` and the native object ID to `record`.

`read` records the archive member that stopped, the reader profile, and the
observed `CMgr.f658` value when available. `record` includes that stop when it
refuses a missing or incomplete body. A stop can include the class, schema,
start offset of the owner tag, and failure offset within the member. These
positions come from the reader's active cursor, including bounded sections.
Unknown details stay unset. The probe uses the pinned reader's layouts.

## Verification

Python 3.14.6 replayed the checked-in
[P03 training part](../../../../../../re/automation/PairedCaptures/P03/solidworks-db1390476325/P03-solidworks-baseline-a.SLDPRT)
with reader `4e408c4ebe49f6057fd63ee7dd2276daee17b94b`.
The source SHA-256 was
`db1390476325f5817e6f80fb4067a3c6df5cc063315604c133ccbeaafdeac357`.
The full walk returned 15 records that matched the existing unused-folder
comparison, including records from both members.

In the same offline process, synthetic class refusals exercised both members.
The positions below are decimal offsets from the start of each member.

| Member | Profile | `CMgr.f658` | Owner, schema 1 | Tag start | Stop |
| --- | --- | --- | --- | --- | --- |
| `Contents/Config-0` | Saved | 1 | `moPrtExplViewManager_c` | 25533 | 25561 |
| `Contents/Config-0-ResolvedFeatures` | Saved | 1 | `moNotesAreaFtrFolder_c` | 1300 | 1328 |
| `Contents/Config-0-ResolvedFeatures` | Ordinary | 0 | `moNotesAreaFtrFolder_c` | 1300 | 1328 |

A synthetic refusal without a reader cursor left the owner and offsets unset.
A folder with matching fields and no body end was refused.
These results cover the diagnostic and completion guard. Unseen parts and
native acceptance are outside this evidence.

[Folder body completion gotcha](../../../../../Gotchas/Conversion/Solidworks/Readers/Records/IncompleteFolderBody.md)

## Recorded training stops and manager trace

The following are recorded training observations, not unseen-case validation or
native acceptance. The six stops were recorded in `Folder840.json`; the two
flat-pattern traces were repeated twice in batch `b9a4b89154ae44b70ff08d6f`
with reader `4e408c4ebe49f6057fd63ee7dd2276daee17b94b`. Offsets are decimal
positions within the named decompressed stream. A null profile or `CMgr.f658`
means the receipt did not record a value.

| Training save under `StructureTraining72fad59b/` | SHA-256                                                            | Stream                               | Profile | `CMgr.f658` | Owner, schema            | Tag start |  Stop | Found |
| ------------------------------------------------ | ------------------------------------------------------------------ | ------------------------------------ | ------- | ----------: | ------------------------ | --------: | ----: | ----: |
| `boundary-cut-solidworks-baseline-a.SLDPRT`      | `a7125651af7a8f7a12310f0d617b0ba7a0d6bba5e73da3d1b62e30fd33bcbc8f` | `Contents/Config-0-ResolvedFeatures` | `saved` |           1 | `moContourChooser_c`, 1  |     20017 | 20041 |    28 |
| `boundary-cut-solidworks-baseline-b.SLDPRT`      | `db6ed351e847001ce29053558a71e3e8634ac03f4a534d84e9b54cf1e7703fbd` | `Contents/Config-0-ResolvedFeatures` | `saved` |           1 | `moContourChooser_c`, 1  |     20328 | 20352 |    28 |
| `sm-cross-break-solidworks-baseline-a.SLDPRT`    | `d4cdc8687aef8a7b6d8d97c7b80a6711b299fe104b865a8820590c96f0da9c92` | `Contents/CMgr`                      | null    |        null | `moSMAndFPFeatIdPair`, 1 |      2157 |  2182 |     0 |
| `sm-cross-break-solidworks-baseline-b.SLDPRT`    | `1091b27db050bfd1122aeca77f548e3dda7b03e606336c3f0075b6bda472876c` | `Contents/CMgr`                      | null    |        null | `moSMAndFPFeatIdPair`, 1 |      2473 |  2498 |     0 |
| `sm-flat-pattern-solidworks-baseline-a.SLDPRT`   | `0bdd28410600b31e3ff90ee3a7489883b037351f8bf967f36969c20e35088f24` | `Contents/CMgr`                      | null    |        null | `moCompSolidBody_c`, 1   |      1964 |  1987 |     0 |
| `sm-flat-pattern-solidworks-baseline-b.SLDPRT`   | `02f01917dafd2fbf33930d4462ab3df2aacfb4d8ad479cb301052feafdc825af` | `Contents/CMgr`                      | null    |        null | `moCompSolidBody_c`, 1   |      1964 |  1987 |     0 |

For both flat-pattern saves, the typed trace records generation 19000 and
condition `0x200`. Its path is `moConfigurationMgr_c` schema 1 (tag 0,
object 2), `f360`, `moPartConfiguration_c` schema 1 (tag 165, object 4),
`fca8[0].body`, then `moCompSolidBody_c` schema 1 (tag 1964, object 13).
The signed 32-bit `fca8` count is one. The manager reader consumed the new-class
header at bytes [1964, 1987) and allocated the child slot, then rejected the
class before reading its body. The child payload and subsequent row fields
`signed 32-bit state` and node `vis` remain unread. No continuation was
attempted. The recorded empty-vector controls and resolved-feature uses do not
establish the populated manager child's grammar or return boundary; a matching
class and schema alone are insufficient to reuse that serializer. The next
proof must establish the manager-specific child serializer and return to
`state` and `vis`, or provide an independently typed populated-manager witness.

## Integration boundary

`FolderRecords.py` is absent from this PR's base `1de9a048dfd9ce0e183f1ad81f25b1370c4bd587`;
this branch adds it. The parallel `codex/folder-gap-outcome` branch also contains
`FolderRecords.py` and the folder decision consumer. Integration must resolve
both branches together and preserve the current consumer; neither branch alone
establishes that combined behavior. No code or branch integration is performed
by this evidence update.
