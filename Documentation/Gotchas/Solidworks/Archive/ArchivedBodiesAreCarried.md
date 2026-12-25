# Archived bodies are carried, not decoded

A saved sketch on a solid face can embed a compressed kernel body in its own record. Hole profiles in the measured saves do not. The reader stores it under `block` with the text `carried, not decoded`.

- Do not treat a completed walk as proof that this geometry is understood. Nothing reads the faces, edges or points inside it.
- Do not skip the body by its length alone. That ends at the same offset, so the walk still completes, but it hides a wrong marker, a damaged chunk or an unsafe size. Keep the marker, chunk and size checks.
- The first length counts from the byte after itself. The second length counts from the byte after itself too, so it is five bytes smaller.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedArchivedBodies.md) for the evidence and limits.
