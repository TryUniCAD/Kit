# Sketch pattern counts are stored twice

The count of a circular sketch pattern is an integer in `moIntegerParameter_c`. The display dimension `moDisplayCircularPattCntDim_c` repeats it as a plain double, so a count of 6 is stored as 6.0. It is not a length and has no unit.

The dimension is also a saved relation. Its type is 77, and each copy is a relation of type 57 between two circles.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedSketchShapes.md) for the evidence and limits.
