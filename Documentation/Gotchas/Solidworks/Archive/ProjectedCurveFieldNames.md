# Projected curve fields can be swapped without a failure

The number fields of `moRefCurve_c` have equal widths, and the measured saves repeat one set of values. Five swaps still complete the walk and pass every native comparison:

- `f884` with `f888`
- `wire_id` with `f884`
- the arrays `f8f8` and `f918`
- `f938` with `f93c`
- the references `f870` and `f858`

Only the loader's read order separates these fields. By accessor name `f938` is the direction and `f93c` is the bidirectional setting, but every capture has reverse off. Do not use either value until a save with reverse on has been compared.

Select the target from bit 2 of `f880` first and the face list second. A face list alone does not show that the curve is projected onto faces.

See the [change record](../../../Changes/Solidworks/Archive/Features/SavedProjectedCurves.md) for the evidence and limits.
