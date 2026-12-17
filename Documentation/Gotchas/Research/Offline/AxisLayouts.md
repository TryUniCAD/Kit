# Temporary axes can reuse another component class

Turbo Tube sketch 250 reuses the axis wrapper but its component token
differs from the one after the inline axis declaration. Check the
moCompFeature_c declaration and earlier wrapper before interpreting
the 13000 payload. A version change alone is insufficient to identify
a compatible layout.
