# A height can look like a circle radius

In a sized rectangle, a point can look like a circle centre to the byte scan. If a sketch size matches the distance to the next point, the scan reports a circle with that radius.

For example, a 39.125 mm by 17.375 mm rectangle showed a circle with a radius of 17.375 mm. The file has no arc.

Read the saved `arcs` and `ellipses` tables of the sketch before you accept such a circle.
`BindTypedShapes` does this for a part with one sketch and one boss. In other parts the scan result stands.
