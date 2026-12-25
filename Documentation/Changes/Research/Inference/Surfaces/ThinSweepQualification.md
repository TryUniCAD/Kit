# Thin sweep qualification

The SOLIDWORKS qualification catalogue accepts the written `sweep-thin` case. It sketches the 30 mm path and a circle of 6 mm diameter on perpendicular planes and requests a one-sided 1 mm thin sweep. Reopened readings include the native profile and path selections, thin settings and solid faces. Independent checks require a 30 mm tube with radii of 3 mm and 4 mm, its exact ring volume, and all four expected faces.

The case first used a 10 mm open line profile. SOLIDWORKS 34.4.1 refuses a thin solid sweep from an open profile, so the written recipe now uses a closed one. Its recipe hash changed with it. A plan that pins the earlier hash must be compiled again before capture. See [the held recipe repairs](../../Capture/SolidWorks/HeldRecipeRepairs.md) and [the profile gotcha](../../../../Gotchas/Research/Recipes/Surfaces/ThinSweepClosedProfile.md).

This route is research capture infrastructure, not a production writer or an acceptance claim. Any mismatch fails qualification.

Verification: the shared compiler process passed against installed interop without launching SOLIDWORKS. Offline synthetic receipt checks of the first, open-profile version accepted the expected solid and rejected changes to profile, path, source identity, volume, side and thickness. The selection marks are described in the [sweep gotcha](../../../../Gotchas/Research/Recipes/Surfaces/SweepProfilePathMarks.md).
