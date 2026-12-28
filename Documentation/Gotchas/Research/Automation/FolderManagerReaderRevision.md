# Folder replay loads layouts from the reader checkout

The automation checkout can contain the replay code while its own SDK
lacks layout modules required by the appearance diagnostic. Testing both
components at the automation revision can give a misleading import failure.

On a generated 1562-byte manager, the SDK at `9d5e68fd35` lacked
`SavedHoleFields`. Reader `4e408c4ebe` provided the needed layouts and
the diagnostic reached the end of the same stream. Both ordinary readers
refused `moCompSolidBody_c` schema 1.

Pin the worker and reader separately. Keep the
[diagnostic result](../../../Changes/Research/Working/Offline/FolderDiagnostics/FolderManagerStops.md)
on the refusal and verify the ordinary read independently.
