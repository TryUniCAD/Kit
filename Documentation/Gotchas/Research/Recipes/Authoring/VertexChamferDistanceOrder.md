# Vertex chamfer distances do not follow the axes

A caller might assume that distance 0 of a vertex chamfer runs along X. On the corner at 40, 20, 10 mm of the seed block, `SetVertexChamferDistance(0, ...)` moves the point on the Y edge. Compare the measured corner points instead of assuming an order. This was observed in SOLIDWORKS 34.4.1.
