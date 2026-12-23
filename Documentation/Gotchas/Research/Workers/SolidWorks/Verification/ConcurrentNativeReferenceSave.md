# Concurrent SOLIDWORKS reference saves

SOLIDWORKS 2026 build 34.4.1 intermittently returned a generic save error while independent builders saved differently named reference parts to separate directories. Across two desktop runs, three failed native saves returned false with error 1 and zero warnings. A successful save in another process finished within 0.13–0.15 seconds of each recorded failure. Another builder returned no document from the native new-document call. The native API did not identify a shared locked file.

The desktop harness serializes the native reference save calls within a campaign and leaves construction and measurement parallel. Each successful save reports the time spent waiting for that mutex and the duration of the call. A bounded retry in a fresh process rebuilds the group if the native save returns those flags or the new-document call returns no part. Failed attempts retain their original flags. An independent native measurement and a fresh saved-edit reopen remain required for every passing case.

See the [desktop trials](../../../../../../re/automation/Acceptance/DesktopReaderWriter20261204/Capacity.json) for the observed cases and their resource measurements.
