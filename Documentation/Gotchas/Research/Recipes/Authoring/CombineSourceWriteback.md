# Combine sources repeat when written back

A caller might write the source bodies again when changing the operation of a combine feature. For add and common, SOLIDWORKS then keeps `BodyA` twice in `BodiesToCombine`. The volume is still correct, so only a source comparison shows the error.

Set only `OperationType` when changing to add or common. SOLIDWORKS moves the main body of a subtract into the source list by itself. Changing to subtract needs `MainBody` and the remaining tool body. This was observed in SOLIDWORKS 34.4.1.
