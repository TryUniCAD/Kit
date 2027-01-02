# Design tracking changes unrelated segment fingerprints

Adding tracking declarations for body attributes should leave an ordinary prism's saved state unchanged.
The [first queue candidate](https://github.com/TryUniCAD/Kit/actions/runs/52356846848) changed the datum report from 3,218,796 to 3,225,790 bytes and broke four other archive comparisons.

`PickVersions` retains undeclared classes in auxiliary profiles.
Adding all four declarations to the shared document vocabulary therefore serialized them twice even when the design contained no tracked body.

Supply the declarations to `MakeDesignProf` where the design selects classes from metadata and closes their dependencies.
Keep the [original fingerprints](../../../../Gotchas/Ci/Queue/AdditiveSchemaReportSeals.md) and check the four body controls alongside the earlier prism, cut and circle archives.
