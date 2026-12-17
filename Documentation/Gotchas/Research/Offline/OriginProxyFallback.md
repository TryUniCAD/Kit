# Origin validation can fall through to a generic proxy

A rejected resolved origin should leave the dimension unbound. The generic
point reader could still recognize its coordinate tail and supply both
references. Eight negative cases in ResolvedOriginTests exposed this,
including changes to the feature identifier, handle and point ordinate.

When the dimension operand matches the invariant component spans of the
unique earlier wrapper, remove it from the generic point index before
checking its owner, class tags and coordinates. Only the strict origin
reader may bind that record. This check is scoped to the recognized
wrapper layout. Run tests/Convert/Solidworks/Core/SketchReader/ResolvedOriginTests.py
and compare retained part sketches before extending it.
