# A SOLIDWORKS keyword diameter can lose decimal precision

The circular sketch keyword annotation contains display text. A saved driving
diameter of 167.07999 mm appeared there as 167.08 mm. A separate 138.5745 mm
reopen appeared as 138.57 mm. Comparing the text-derived scalar as if it were
the owned value can block the typed projection or cause the compatibility reader
to miss the sole closed profile.

Read the typed radial record and its checked physical circle. Use the keyword
only to corroborate the physical diameter at the saved document precision.
An integer label can omit trailing zeros from a two-decimal setting. Require
whole-profile framing, provenance and owner checks before replacing the
compatibility representation.

[Reader behavior and evidence](../../../../Changes/Research/Readers/SolidWorks/Sketch/CircleDiameterPrecision.md)
