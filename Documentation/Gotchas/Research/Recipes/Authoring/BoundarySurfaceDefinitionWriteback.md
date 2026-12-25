# Boundary surfaces refuse definition changes

`GetDefinition` on a boundary surface from sketch lines returns readable `IBoundaryBossFeatureData`. Writing it back fails even when nothing was changed: `ModifyDefinition` returns false or the next rebuild reports error 1, and the surface body is lost. Every curve influence value, the merge and trim options and the tangency type gave the same result, with and without selection access.

The feature also has no driving dimension. Its recipe therefore has an inch variant but no driving edit. This was observed in SOLIDWORKS 34.4.1 on the `boundary-surface` recipe.
