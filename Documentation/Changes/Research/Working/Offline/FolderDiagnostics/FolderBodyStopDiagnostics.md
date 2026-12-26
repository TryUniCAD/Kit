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
