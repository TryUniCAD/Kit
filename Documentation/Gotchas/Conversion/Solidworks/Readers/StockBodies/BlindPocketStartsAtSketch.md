# A Front Plane pocket starts at the sketch face

## Expectation

Copy the reverse flag from the [earlier pocket inputs](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/tooling/sw2026/AuthorSdkPocketInputs.py) directly to the neutral extrusion.

## Actual behavior

The [ordinary blind cut](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/OrdinaryBlindCutSource2026.md) starts at the base of the boss.
Both sketches lie at zero and the removed volume runs toward positive Z.
The native cut uses the inward direction convention and stores one in `moEndSpec_c.f8c`.
Reversing the neutral extrusion along the same sketch normal instead sends the tool out of the stock.

## Workaround

For this single-stock shape, request forward travel on the Front Plane and set the native reversal only when constructing the end.
The [archive readbacks](../../../../../../re/solidworks/measurements/2026/SharedPocketBosses01.json) show a sketch start, one blind distance and no second end.
Keep the [face-supported case](../CutReverseFlagUsesInwardSketchDirection.md) separate.
Do not place the opening on the far cap or extend this mapping to other supports without measurements.
