# Display precision can hide a driving diameter

A saved 18.354 mm driving diameter appeared as 18.35 in the feature XML.
Exact comparison to that label lost its retained scalar and operand.
Eight additional saves at 14.055 and 16.795 mm placed the binary value
up to two representable steps beyond the calculated half-step boundary.
Use a bounded display interval only to corroborate a uniquely owned scalar.
Preserve the measured binary value. Other display dialects require
separate evidence.

[Measured native comparisons](../../../../Changes/Solidworks/Inspection/Presentation/RoundedDiameter.md)
