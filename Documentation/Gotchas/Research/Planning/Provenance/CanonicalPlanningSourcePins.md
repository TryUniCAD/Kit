# Planning manifests must hash committed source bytes

Expected: regenerating views on Windows produces source pins that verify against the committed Git blobs.

Observed: writing Links.json and AutomationSteps.md through Windows text defaults produced CRLF bytes. Git committed LF bytes, while Manifest.json retained the CRLF hashes. Both mismatches were exactly line-ending changes. Strict generated reconstruction correctly refused them.

Workaround: canonicalize task-owned source inputs to LF before regeneration, then compare every SourceHashes entry with its committed blob. Preserve original measured receipts and do not rewrite their pins. PR509 commit e7fa1568659a6905ed14fb1b2fce909f48e597cd repairs these two manifest hashes without changing runtime or the collector.
