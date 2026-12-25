# Composite curves keep an old segment count

After an edit joins two edges instead of three, `IReferenceCurve.GetSegmentCount` on a composite curve still returns three. A forced rebuild, suppressing and restoring the feature do not refresh it. The saved copy reports the correct count.

The recipe edit moves the path to three other edges, so the count stays the same and the length and end points show the change. This was observed in SOLIDWORKS 34.4.1.
