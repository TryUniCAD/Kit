# Scale input rejects a named parameter expression

On Fusion build `2706.1.17`, a user parameter named `scale_factor` existed and evaluated to 1.5. `ValueInput.createByString("scale_factor")` returned an input, but `ScaleFeatures.add` rejected it with `invalid expression`. A numeric string `"1.5"` and `ValueInput.createByReal(1.5)` both created the intended uniform scale.

Create the feature with the current numeric value, then set `Feature.scaleFactor.expression` to `"scale_factor"`. Read back its dependency parameters and verify an edit changes the independently expected geometry. Do not retain only the numeric literal: that would lose the driving user-parameter relationship.

The real-input contrast retained the exact dependency, uniform origin-based scale, factor-1.5 volume 27,000 cubic millimetres, factor-1.65 volume 35,937, restoration and saved baseline reopen. Both native controls passed. A canonical committed capture remains a separate required check.

Evidence: native job `082e4b3ce3df1aa1fe6cd791e36b7ca8`; report SHA-256 `d728d60f57fe537ab5c834f2b3cbea9de360e4b8d4faaf68401a43de07e86d96`.
