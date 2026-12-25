# Editing a plane built from references

`IRefPlaneFeatureData.ReverseDirection` looks like the setting to flip a plane. The API help marks it obsolete. Its replacement, `ReversedReferenceDirection`, does not apply to a plane defined by references and constraints, which is how `InsertRefPlane` builds a coincident, parallel, perpendicular, mid, projected or tangent plane.

What can change on such a plane is the reference itself: `Reference[index]`, with `Constraint[index]` beside it. The capture recipes therefore edit the plane by choosing another reference. The `Selections` property is read-only.

A tangent plane has a second solution on the opposite side of the cylinder and no other reference to choose. The recipe tries the reversed direction first and then the flip options of the constraint, and accepts only a plane that lands on the other side. The flag used to create it, 8224, reads back as 288, so the written and the read value cannot be compared directly.

Whether SOLIDWORKS accepts and restores each write still needs a live capture.
