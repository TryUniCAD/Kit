# Hole and extrusion face sketches have different region contexts

Expectation: every circle supported on a seed face has the two-region count
observed for the existing extrusion profile.

Actual behavior: all48 retained simple-hole observations on source823 have one
fully defined owned circular region, one closed contour, matching entity ownership
and the expected pi times radius squared area. The accepted extrude-up-to control
has two regions. The shared verifier's unconditional two caused all four holes to
be rejected after20 archives were saved.

Workaround: require exactly one only for the canonical simple-hole operation;
retain exactly two for extrusion/revolution face profiles. Preserve every contour,
geometry and area guard. A shared acceptance of either count would hide errors.
The original rejected run is preserved; conditional profile replay does not grant
whole native acceptance or fill the later affected-body evidence requirement.

Region counts must also be exact integers. Numeric equality alone would treat True and1.0 as1; the supplemental real-profile process controls explicitly reject both without changing valid integer observations.
