# Folder source read diagnostics

For unsupported manager pairs and component bodies, the optional
[folder manager diagnostic](FolderManagerStops.md) records the trial under the refused source.

Run the existing `DecisionWorker.py` command under `read_folder_record`. For each admitted source,
the worker checks the source hash again, then reads every requested folder record. If the typed
walk stops or a requested record fails, the worker discards that source's record batch and
continues in source hash order.

Open `Decision.json` or `Decision.md` from the worker evidence. The report lists each per-source
failure and retains any records from fully read sources. A job where every admitted reader call
fails still publishes both diagnostic files, with no source evidence entries. In a mixed job
the refusal list can name excluded sources by their expected hashes, while the records and
source evidence entries contain only fully read, admitted sources. A job with no admitted
readable or reader-failed source has an empty evidence list.

Any source refusal leaves the gap open as `waiting_evidence`. Setting an unused folder aside
requires complete reads of every usable source and the existing unused-folder comparison.
The replay tools retain their existing identities and hashes. The report authorizes no
capture and provides no repair credit or native acceptance.

## Verification

The historical result metadata for 20 blocked folder jobs showed no evidence entries. These results cannot identify the original tool bytes individually. The same jobs have not been retried.

A synthetic Windows process exercise checked 23 scenarios. A mixed job retained two records and ten refusals, with byte-identical repeat reports. Four reader failures produced two diagnostic files and zero records. Denied-only inputs produced no evidence. A second exercise covered mixed and incomplete records, denied custody, total failure and complete unused folders. See the [stopped walk warning](../../../../../Gotchas/Research/Automation/StoppedFolderWalk.md).
