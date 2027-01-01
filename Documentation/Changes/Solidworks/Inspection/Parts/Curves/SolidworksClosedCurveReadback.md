# Closed curves and sized rectangles read back completely

The public reader now shows more of a part with one sketch and one boss. It takes these facts from the typed sketch tables:

- The support plane is the plane that the sketch refers to. Before, a circle on the Top Plane was reported on the Front Plane.
- A fixed centre of a full circle or ellipse is a `fixed` relation on the centre. The stored code is 17.
- A full ellipse is a closed profile.
- The first boss is `create`, not `join`.
- A circle that was guessed from a matching size is removed if the sketch has no arc.
- A rectangle whose sketch is in the configuration stream has its four lines and axis relations.

## Write a circle part again

A circle part that was read back can now be written again. The writer uses the stored metre values of the centre, the radial size and the depth.
It then reads the new part and compares the complete document with the input. Any difference stops the write.
Both measured circle parts give the same file again, byte for byte. The three other sizes also give the same bytes.
The receipt rule does not change: only a measured file is published.

## Limits

- These facts need a part with one sketch and one boss, and a typed graph that Kit can read to its end. Other parts are unchanged.
- An ellipse part that was read back cannot be written again. The file stores three points. The neutral ellipse stores two radii and an axis, and the three points cannot be calculated back exactly from them.
- A sized rectangle that was read back cannot be written again. The public sketch does not show the relation between the corner and the origin.

See [the matching size gotcha](../../../../../Gotchas/Solidworks/Archive/Sketches/MatchingSizeLooksLikeCircle.md) and [the equation gotcha](../../../../../Gotchas/Solidworks/Archive/Sketches/EquationsMoveTheSketch.md).
