# A configured folder worker can match several gaps

A private queue can have only one configured worker and still select an
unexpected gap. In a two-row synthetic selection, History and Comments
both used `read_folder_record`. An ordinary wake launched History at rank
zero while Comments remained queued at rank one.

Keep the complete selection and ranking together and use the
[scoped folder commands](../../../Changes/Research/Working/Offline/FolderDiagnostics/ScopedFolderAttempt.md)
to bind the intended job. Configure the script by absolute path. Relative
script names can leave the script bytes outside the command fingerprint.
The scoped planner rejects them. Retain the same store so an unchanged
attempt cannot be repeated by discarding its history.
