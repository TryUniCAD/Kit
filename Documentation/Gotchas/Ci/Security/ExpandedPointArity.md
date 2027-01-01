# Explicit coordinates preserve point arity in the Python analysis

A sketch point is a two-coordinate tuple. Expanding it into a tuple with a third coordinate of zero produces three coordinates in Python. The [scanner on the shared revolutions](https://github.com/TryUniCAD/Kit/pull/1004#discussion_r5118780410) inferred two elements for this call and reported a mismatch at the three-variable assignment in the placement helper.

Destructure the planar point at the caller and pass all three coordinates explicitly. Keep the helper's three-dimensional input and its strict assignment. Run the full PR analysis on the new revision. Both classic preparation digests and the ordered streams still require comparison through the integration suite.
