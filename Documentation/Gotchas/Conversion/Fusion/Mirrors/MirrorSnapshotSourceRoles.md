# Mirror snapshots retain a separate pattern source

## Expectation

The snapshot contains the final reflected solid and the ordinary extrusion tool and sketch sheets.
Its pattern cache recipe addresses the saved `Body` object.

## Actual behavior

The exposed body-mirror baseline has four snapshot roots and 269 records.
The roots contain the unreflected pattern source, unreflected extrusion tool, profile sheet, and sketch sheet.
Their disjoint reference closures contain 101, 99, 34, and 34 records.
The pattern cache's `EntityRecipe.m_entityId` addresses the original `DcBody` anchor, not its `Body` record.
The snapshot is not the final two-body journal state.

## Workaround

Resolve the pattern source's operand association before interpreting its passive snapshot identity.
Check the recipe against the selected `DcBody` anchor.
Check both snapshot solids against the live seed dimensions and preserve each sheet's independent owner.
Use the journal for the original and reflected final solids.

## Evidence

The [mirror replay report](../../../../../re/CadMirrorStrict20261205/Evidence/Report.json) retains the source hash and four role closures.
The [change entry](../../../../Changes/Fusion/Readers/FusionBodyMirrorProjection.md) states the bounded scope and remaining qualification.
