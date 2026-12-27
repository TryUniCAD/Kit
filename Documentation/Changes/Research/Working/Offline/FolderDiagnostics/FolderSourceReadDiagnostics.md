# Folder source read diagnostics

The offline `read_folder_record` worker checks all usable sources in source hash order.
When an admitted source fails to read, the worker continues with the next source.
The report includes the records from each source whose requested records all read successfully.

Use the existing [offline decision worker command](../OfflineDecisionWorker.md#use) under the
`read_folder_record` worker key. Open `Decision.json` or `Decision.md` from the worker evidence.
In `Decision.json`, `refused` lists the source hash and the first failure for each unavailable source.
For read failures, it also gives the exception type and the feature identifier when available.
The worker limits the reason to 400 characters and the feature identifier to 160 characters.
If any usable source is unavailable, the gap stays open with outcome `waiting_evidence`.
Setting a gap aside as unused requires complete reads of all usable sources.

## Verification

Eight fresh Windows processes ran with Python 3.14.6 and synthetic parts and reader responses.
The mixed run retained two successful sources after archive and record failures.
It also reported a missing file, a source excluded by the ranking, and a source with no listed records.
The repeat produced byte-identical JSON and Markdown.
The all-failed and stored-value cases waited for evidence. The complete unused case was set aside.
The worker refused a changed selection pin and a dirty reader before reading parts.
An interrupt stopped publication.

The smoke establishes the worker's reporting and decision behavior with synthetic inputs.
It supplies no CAD format, held-out part, or native acceptance evidence.
