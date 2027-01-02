# Simple hole dimension ownership

The SOLIDWORKS reader recovers the exact driving depth and profile diameter for supported simple holes in ordinary version 19000 parts. SOLIDWORKS can display both as `D1`. The reader uses the native sketch-hole owner and its linked sketch, then binds the radial parameter and parallel distance independently. It preserves the display text and original scalar offsets.

The radial dimension must carry an active circular operand. The blind depth must resolve to a typed parallel-distance record using the archive class map and agree with its saved distance points. Both values must agree with the document's display precision. Through-all controls keep their diameter and retain the absence of a driving blind-depth declaration. Unsupported or incomplete field routes leave normal fallback behavior in place.

## Process evidence

The strict public SDK was compared to independent SOLIDWORKS reopens of 70 retained files across 14 Run07 checkpoints. All 70 profile diameters and 56 blind depths matched. Repeat reads produced the same neutral JSON. The inch control in checkpoint `fc4968ecadeccba19c638a251aad3bf44c8e6f6757c172d8727308140bf26d0b` recovered a 7.6577 mm diameter and 5 mm depth while preserving the original 0.3 and 0.2 inch displays. The saved diameter edit recovered 7.274815 mm from the binary scalar. A rebuilt copy with the radial operand changed and another copy with the parallel depth witness changed each retained both unresolved inch dimensions.

The validated scope is dimension ownership and value. The hole geometry, full feature semantics and portable qualification still require independent evidence. See [the ambiguity boundary](../../../../../Gotchas/Research/Readers/Hole/HoleDimensionOwners.md).
