# Native parts name their author

Expected: a part made from the default template, with no custom properties, holds only
the model.

Actual: SOLIDWORKS 2026 writes the Windows user name and local folders, including the
user's temporary folder, into compressed streams of every part. A text search of the
file does not show them.

Decompress the streams and search them before publishing a part. Removing the text
changes the file hash, so decide this before parts are bound to evidence. The
[boss direction captures](../../../Changes/Research/Working/Offline/PrincipalBossDirectionCaptures.md)
publish hashes and records instead of the parts.
