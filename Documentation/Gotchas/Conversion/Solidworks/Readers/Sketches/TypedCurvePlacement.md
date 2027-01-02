# Typed curve placement can mask a rejected sketch reference

A sketch whose local plane owner fails validation must retain its fallback classification.
The [queue placement check](https://github.com/TryUniCAD/Kit/actions/runs/53225688342/job/164827084171) found that reading a profile plane before confirming the closed curve could promote an unrelated line sketch to explicit plane support.

Apply the typed placement only after the closed circle or ellipse has been read.
Keep the existing sketch when that read fails. Sweep paths still try the separate arc reader.

The unchanged placement check passed locally on 144 files in both read modes, including nine unqualified reference fallbacks and ten rejected references.
The offline writer checks passed for five circles, three ellipses, four sized rectangles and four sweeps. These checks do not establish fresh native acceptance.
