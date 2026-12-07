# Move-body selection access requires the document coclass

Most existing catalogue feature definitions accept `IModelDoc2` in `AccessSelections`.
The installed `IMoveCopyBodyFeatureData.AccessSelections` signature instead takes `ModelDoc2` and `Component2`.
The real compile-only process rejected the uncast interface argument before any application could launch.

Cast the existing native document to `ModelDoc2` when accessing a move-body definition.
Keep the owned document, selection-access lifetime, and `ModifyDefinition` behavior unchanged.
The fix applies to definition readback and driving edits.
The initial compiler proof reported three failures in 7.37 seconds; no native capture ran.
