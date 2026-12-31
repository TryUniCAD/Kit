# Assembly paths also occur in provenance

It is easy to look only at the source paths on linked documents and component definitions when removing private staging directories.
The [pinned engine read](../../../Changes/Research/Readers/Assembly/PinnedAssemblyReplay.md) at `4ace13ff688750e6d1043a3b2f04e6fb1470de09` contained 4,144 occurrences of the manifest directory.
The `source_document`, `stream` and `source_stream` fields accounted for 4,018 of them.
Some values also contained a stream suffix.

Restore each exact pinned path wherever it occurs, including inside the stream label.
Preserve the suffix and the spelling of the manifest name. Reject any remaining temporary directory before recomputing [semantic identity](PinnedAssemblyMateSources.md).
Compare both the neutral document and its receipt across different staging directories.
