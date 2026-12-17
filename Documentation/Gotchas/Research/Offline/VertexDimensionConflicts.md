# Vertex coordinates can invalidate apparent dimension bindings

An opaque sketch entity may participate in a distance through its marker index.
After projection to a point, the ordinary pair validator can compare the two
class codes and coordinates. Seven prior bindings in the retained parts now
fail these checks. In BLOQUE V8 sketch 562 the two points differ by 462 mm
along one axis while D1 stores 5 mm. Keep the saved operands and dimension
value unresolved until the correct class and slot mapping is demonstrated.
Do not restore the binding by proximity or skip the pair validator.
