# Different catalogues can publish to the same repair profile

The catalogue ownership lock includes the report hash. Two catalogues can
therefore own separate jobs while writing the same evidence profile. During
the staggered supplement replay on Windows, a worker recorded error 5 when
replacing EvidenceProfile.json. A later successful result hid that error in
the final aggregate.

Coordinate publication by repair scope, and write the archived intake before
publishing its current manifest. Inspect individual repair result files as
well as the final queue status. The [queue failure](https://github.com/TryUniCAD/Kit/actions/runs/53329677396/job/165157505603)
did not expose its individual errors, so the Windows error alone cannot
identify the Linux cause.
