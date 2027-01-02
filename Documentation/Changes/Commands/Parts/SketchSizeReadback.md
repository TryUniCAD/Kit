# Preserve exact sketch sizes through JSON edits

A generated circle or dimensioned rectangle can now use a three-decimal size or a computed value such as a 10% increase without first rounding the JSON input. Use the existing [part conversion workflow](SolidworksPartConversion.md).

The reader checks the public corner at the precision used by the sketch marker and takes the length from the driver. When two input values map to the same metre word, the converter requires a second write to reproduce the same archive hash. The full model comparison and native publication gates still apply.

Run `python -B re/tooling/sw2026/CheckPartConversion.py` with the writer dependencies. The seven-family check passed for 28 base parts. Across both compressors all 94 generated edits matched the 282 previously measured states without rounding the inputs. The comparison rejected 734 altered models. This replay used retained measurements and did not open the 94 converted files in SOLIDWORKS.

See [sketch size conversion](../../../Gotchas/Conversion/Solidworks/Archive/Geometry/SketchSizeConversion.md).
