# Saved feature choices

The live registry added controls that are choices, not sizes. The reader did not publish them, so the recipes stayed `partial` with "no reader scalar tracks the control".

## Public document

Each choice is one driving parameter on its feature step. Its provenance is the span of the saved object that holds it.

| Parameter | Features | Saved field | Values |
| --- | --- | --- | --- |
| `MergeResult` | Extruded boss after the first body, `moICE_c` | `moEndSpec_c` +0x128 | 0 or 1 |
| `MergeResult` | Body mirror, `moMirrorSolid_c` | +0x9c0 | 0 or 1, saved as 0 or -1 |
| `ConsumeBodies` | Split, `moSplit_c` | +0x918 | 0 or 1 |
| `TwistAngle` | Sweep and swept cut, `moSweep_c` and `moSweepCut_c` | +0xaa0, with the type at +0xa98 | Radians |

A choice is not published when its number is not a known off or on value, when the walk does not reach the end of its owner, or when the owner is not unique.

A twist is published only for type 0 (no twist) and type 8 (constant twist along the path). The angle must agree with the saved turns, and the twist dimension must be there only for type 8.

## Records

The saved reader now follows `moSweep_c`, `moSweepCut_c`, `moWireContact_c`, `moTwistDataForBiDirectionalSweep_c`, `moEndPointRef_w`, `moSweepSideSurfIdRep_c`, `moCompProfile_c` and `moAngleUserUnits_c`, at schema 1 and only on the saved source path. The cold path and the writer have no new support.

## Evidence

Field order, widths and conditions come from static analysis of the installed version 19000 loader. No listing is stored. Its named accessors also give the meaning of each field:

- `getMerge` returns the merge field of `moEndSpec_c` and of `moMirrorSolid_c`
- `getConsumeCutBodies` returns the field of `moSplit_c`
- `setDimOwnerAndNames` of `moSweep_c` takes the value of the twist dimension from +0xaa0

The saves agree. Between the baseline and the edit of only one control, that field follows the control in all four roles of each recipe.

| Recipe | Control | Training | Validation |
| --- | --- | ---: | ---: |
| `extrude-up-to` | `merge_result` | 10 | 10 |
| `split-body` | `consume_bodies` | 8 | 8 |
| `sweep-boss` | `twist_deg` | 8 | 8 |
| `mirror-body` | `merge_result` | 8 | 8 |

All four recipes become `qualified` with the live checks. `moICE_c` holds 0 in the `combine-add` and `combine-common` saves, where the tool stays a separate body.

## Altered bytes

One bit was changed in each byte of the owners and of the new sweep records, 2,993 bytes in total. Each change was refused or gave a different record. All 32 bits of each saved choice were then changed one at a time. Each change gave the other value or removed the parameter.

## Limits

All saves are exposed training evidence. This is not held-out validation, native acceptance, lossless conversion or writer support.

- `boundary_choice` of `surface-planar` stays held, because the save has only a reference to the sketch
- A twisted sweep also publishes its twist dimension, for example `D4`. A recipe whose twist is never zero would find two equal values
- Swept cuts with a twist, twist types other than 0 and 8, and twists in a second direction were not measured
- `moEndPointRef_w` is not in any save that was read
- Thin sweeps stop at `moSideFace3IntSurfIdRep_c`, and surface sweeps at `moSweepRefSurface_c`
- The merge choice of lofts and swept bosses is not read

See the gotchas on the [first boss](../../../../Gotchas/Solidworks/Archive/FirstBossMergeFlagIsNotAChoice.md), [mirrors](../../../../Gotchas/Solidworks/Archive/MirrorMergeCanBeMinusOne.md), [sweep twist](../../../../Gotchas/Solidworks/Archive/SweepTwistNeedsItsType.md) and [planar boundaries](../../../../Gotchas/Solidworks/Archive/PlanarBoundaryIsAReference.md).
