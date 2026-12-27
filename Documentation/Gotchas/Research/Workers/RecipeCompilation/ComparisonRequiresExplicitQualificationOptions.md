# Whole-catalogue comparison requires explicit hole qualification inputs

The default `CompareRecipeCompilations.py --capture` sweep asks every
part builder to compile from its recipe ID alone. At `b152face` it stops at
`hole-depth-qualification` because that case requires `hole_depth_mm`.
`hole-support-qualification` also requires an explicit `seed_height_mm`.

For a scoped comparison, supply the relevant names to
`compiled_parts(names)` and use the resulting snapshot with `--compare`.
The matched pattern study used this path to compare the three guided
pattern defaults. For a comparison that includes either hole qualification
case, compile the pinned case with its required option.
