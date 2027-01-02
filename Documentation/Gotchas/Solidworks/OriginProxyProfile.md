# A sketch origin reference can look like a second profile member

A standalone circle has one profile curve. After the reader resolved the
[external point](Archive/OuterPointsLookLikeLines.md), it counted the origin
reference alongside the circle. The standalone reader then skipped the sketch,
leaving a fallback body and losing the coincidence and native segment identity.

Keep the reference as construction geometry when the validated point owner in
the same stream is an origin feature. A point at zero alone cannot prove this.

The [failed queue run](https://github.com/TryUniCAD/Kit/actions/runs/53195013219)
exercised the public reader. After the fix, 87 circle and diameter compatibility
cases and three offline circle writer cases passed locally.
