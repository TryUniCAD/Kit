# Circle diameter display midpoint

A 38.085 mm SOLIDWORKS circle can display as 38.09 mm at two decimal
places. Subtracting the binary numbers can put the difference just above
0.005 mm. An open interval comparison can reject the valid display and
leave the standalone sketch with a fallback body.

Round the saved physical diameter at the documented decimal precision.
Check the result against the keyword label after proving the closed
profile and diameter ownership. Retain the scalar from the archive.
[Reader behavior and evidence](../../../../Changes/Research/Readers/SolidWorks/Sketch/CircleDiameterDisplayTies.md)
