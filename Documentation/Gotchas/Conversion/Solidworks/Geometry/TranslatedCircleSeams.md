# Translated circles can lose the separation between seams

A shared centre and unequal positive radii can still yield one stored seam.
With centre X at 0.125 m, 0.03125 m and the next larger binary64 number both
put the seam at 0.15625 m. A test of each circle against the centre alone
admits both. Even separate seams can give inaccurate radii. At X equal to
2 to the power 53, adding 5.5 and 2.5 yields displacements of 6 and 2.

Order the actual positive X seam coordinates strictly after translation.
Check each displacement against its authored radius with the existing
[relative tolerance](../../../../../re/solidworks/WriterResearch/AnnularBoss/RadialValues.py)
of 1e-14 and no absolute floor. Keep the authored value for the parameter,
including its last bit when the difference is within tolerance.
The [profile cases](../../../../../tests/Convert/Solidworks/Core/PairedRadii/PairedRadiiTests.py)
cover both failures and retry from an unchanged document.
