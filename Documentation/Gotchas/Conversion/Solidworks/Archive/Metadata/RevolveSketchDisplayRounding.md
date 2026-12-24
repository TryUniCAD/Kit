# Revolve sketch display rounds saved lengths

The SOLIDWORKS KeyWords entry can display a cut revolve sketch height as
2.75 mm while the saved metre scalar and both sketch points encode 2.7535 mm.
Exact comparison to the display text can miss that scalar.

Resolve the uniquely named length inside the owning sketch. Check the two
saved point handles and the document's display precision before using the
stored value. Keep the rounded display result if the evidence disagrees.
[Revolve sketch length precision](../../../../../Changes/Research/Readers/SolidWorks/FeatureOwnership/RevolveSketchLengthPrecision.md)
