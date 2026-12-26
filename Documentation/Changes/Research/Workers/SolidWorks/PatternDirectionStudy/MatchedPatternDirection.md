# Matched curve pattern direction study

The SOLIDWORKS catalogue compiler accepts this explicit training case for
the pinned `pattern-curve` recipe.

```json
{
  "recipe": "pattern-curve",
  "options": {
    "pattern_direction_study": "sketch"
  }
}
```

The compiler checks the existing written recipe and block seed pins. It
accepts the study only with the baseline variant, XY basis and direction 1.
The option is absent from the catalogue defaults and generated variants.
Compile the matched edge case by omitting the study option. Keep the two
cases in separate capture directories because they share the recipe ID.

## Fixture

Both cases use a 40 × 20 × 10 mm block and a 4 mm diameter, 3 mm high
boss centered at (5, 5, 10) mm. Both use a count of three, 15 mm spacing,
Transform Curve and Align to Seed. The study adds one fully constrained,
non-construction line in `PatternDirectionSketch` on the Front Plane. It
runs from (2, 3, 0) to (38, 18, 0) mm and has no solid-face support.

| Expected measurement | Block edge | Independent sketch |
| --- | --- | --- |
| Boss centers in XY (mm) | (5, 5), (20, 5), (35, 5) | (5, 5), (245/13, 140/13), (425/13, 215/13) |
| Solid body count | 1 | 1 |
| Volume (mm³) | 8000 + 36π | 8000 + 36π |
| Center of mass XY (mm, rounded) | (20, 9.93030) | (19.98392, 10.01072) |
| Bounds (mm) | (0, 0, 0) to (40, 20, 13) | (0, 0, 0) to (40, 20, 13) |

The study's positions are predictions. The line direction in XY is
(12/13, 5/13). Apply 0, 15 and 30 mm of travel along that direction to the
seed center. Weight the three resulting boss centers and the block center
by their volumes to get the predicted center of mass.

## Native checks

Before creating the pattern definition, the builder checks the identities
of the marked sketch segment and marked seed feature. The capture then
reads the actual direction and patterned seed from the native definition.
The checker requires an exact match to the guide's segment and seed
feature, the guide in the pattern's native parent list, the sketch support
and endpoints, and the predicted solid and instance geometry. This uses the
[SOLIDWORKS pattern selection API](https://help.solidworks.com/2025/english/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.ICurveDrivenPatternFeatureData.html).

## Verification

The catalogue capture library compiled against installed SOLIDWORKS
interop assemblies without starting SOLIDWORKS. The C# configuration
checker accepted the three default guided patterns and the study, and
refused a substituted sketch owner and a study program with its option
removed. Python compilation preserved the three default cases byte for
byte. The Python checker accepted a synthetic study receipt and refused
eight mutations affecting direction identity, parent identity, parent
list, support, construction geometry, seed identity, instance location
or center of mass.

Native feature creation, reopening and unchanged rebuild are unverified.
This training study is inactive in the live plan.
