# Counted sketch diameter ownership

SW-AUTO-PIPELINE extends the reader on #694. Run the pinned SOLIDWORKS
research reader on a native part and inspect its sketch constraints.
The short driving diameter layout now checks the point and line boundaries,
circle count, scalar, handle and zero-based slot. The target must have the
addressed native offset and agree with the measured diameter. Native radial
operands no longer borrow a point from the length lookup. Profile references
retain their existing binding.

[Replay evidence](../../../../../re/automation/Acceptance/RadialSource/DiameterSlots.json)
covers 3,214 constraints across 58 parts. The SDK corrected 24 point links,
added 22 circle links and cleared 30 unsupported references. The reader
process test checked eight equal circles. Altering the count, slot range or
diameter prevented binding. Moving the slot selected the adjacent circle.
The paired job on #702 retained 372 unresolved entries and exit 3.
[Handle collisions](../../../../Gotchas/Research/Offline/DiameterHandleCollision.md)
remain relevant for other layouts. No native conversion qualification.
