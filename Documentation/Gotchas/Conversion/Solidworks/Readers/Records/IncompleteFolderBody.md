# Matching fields can come from an incomplete folder body

The archive reader registers a node before it reads that node's body.
A nested body can fail after the outer folder already has an ID, a name,
and fields that match the unused-folder comparison.

Require the reader's `EndOffset` before using that comparison. The reader
sets it after the body callback returns. Keep the gap open when the target
body has no end. Report the failing stream and reader position when the
reader supplies them.

[Offline folder diagnostic and P03 evidence](../../../../../Changes/Research/Working/Offline/FolderDiagnostics/FolderBodyStopDiagnostics.md)
