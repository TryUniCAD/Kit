# A folder ranking can survive a change of intake names

The intake batch key includes distinct content digests. Renaming a file or
adding another name for the same bytes can preserve that key and ranking.
The worker uses every current name for the reserved-source check.

At `4231c1eb7e` a synthetic alias addition preserved the reviewed folder
plan and reached the recording worker. Review the
[intake listing digest](../../../Changes/Research/Working/Offline/FolderDiagnostics/FolderIntakeBinding.md)
alongside the ranking. Retain the original arrival records separately.
A later matching listing cannot prove the history of the staged files.
