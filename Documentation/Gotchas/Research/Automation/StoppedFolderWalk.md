# A stopped folder walk can return an object

A folder reader can return a source object even when the resolved walk stopped. A record
reached before that stop does not establish a complete source read. Check the returned
stop before accepting a source's folder record batch. The synthetic stopped-walk case
returned a source with a stop and produced a refusal with zero records for that source.

See [folder source diagnostics](../../../Changes/Research/Working/Offline/FolderDiagnostics/JoinedFolderSourceReadDiagnostics.md).
