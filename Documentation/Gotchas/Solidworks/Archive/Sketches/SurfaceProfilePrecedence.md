# Surface operation profile inference can mask a saved parent

The generic surface operation decoder historically used the last sketch in the
timeline. A planar surface can consume an earlier sketch even when a second
sketch immediately precedes the surface. The specialized operation path also
used to skip the concept parent resolver, so a valid saved alias could not
correct the inferred profile.

Resolve the saved concept parents for the shared surface operation path and use
the sole resolved sketch as the operation profile. Compare the decoded input
against the native feature graph on both sides of the choice.

See [saved surface parents](../../../../Changes/Research/Readers/Surface/SavedSurfaceParents.md).
