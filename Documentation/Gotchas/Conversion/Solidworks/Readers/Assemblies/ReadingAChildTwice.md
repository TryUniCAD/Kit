# A child assembly can change between document and mate reads

Loading a linked document fixes the revision of its geometry and features. Previously the parent reopened the child path for mates. A file saved between the two reads could silently pair the first document with a different set of mates. A failed component read in partial mode could also escape the diagnostic path when the mate reader tried the same file again.

Use the [retained child archive](../../../../../Changes/Solidworks/Inspection/Assemblies/NestedMateSources.md) for a linked import. Check its digest before parsing. If linking failed, preserve that failure. Only an explicitly deferred import should open the sibling directly for mates. A missing source and a resolved file that cannot be mapped remain distinct diagnostic conditions.

The [process observation](../../../../../../tests/Convert/Solidworks/Assembly/MateSources/ChildProcess.py) counts opens of the selected child independently of directory enumeration.
