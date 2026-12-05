# Malformed continuation can erase earlier findings

A continuation was expected to retain the first validated report until its replacement passed validation. The runtime copied the second report into the retained output before parsing or validating it. A truncated second JSON document therefore replaced a valid first report containing a P2; finalization produced an empty synthetic report and the native preview stated that no findings were reported.

Validate the complete candidate envelope, revision, findings and applicable source completion before replacing retained output. Preserve prior validated findings across turns, including failed transports. Write the validated replacement separately and rename it atomically, so a failed staging write cannot truncate the retained report. Keep malformed per-attempt output separately for diagnosis. An absent finding in a later report is not an implicit retraction of a prior validated blocker.

The process regression runs the real collector, immutable MCP reader, runtime turns and native publication preview. It covers malformed JSON, a wrong revision, interruption, a failed replacement write and a valid five-point continuation omitting an earlier P2. Each preserves that P2 and emits `REQUEST_CHANGES`; no live model or publication API is involved.

[Repair and verification](../../../../Changes/Review/Runtime/CompleteSourceAssessment.md)
