# A cut face support can follow the body creator

## Expectation

The earlier extrusion selected by a cut is always a `join`, and a first boss can only be classified as `create` when it is the final feature.

## Actual behavior

The campaign's 66 admitted two-operation P04 archives have an earlier boss that creates the selected body, followed by a cut. The complete configuration and resolved history proves the creator and closes after the cut. Restricting creation to a terminal one-operation part mislabels that first boss as `join`.

Correcting only the label exposed another guard: `FindCutBoss` required `join` exactly. It then refused the proven historical face support and left the cut with a provisional frame and no physical direction.

## Workaround

Publish first-body creation only after complete history and exact operation, profile, transfer and body ownership checks. Let the historical cut support consume that proven `create` or an existing valid `join`, while retaining unique identity, active state and earlier ordering. Verify the resulting cut frame, physical direction and full geometry together.

The [baseline and repaired evidence](../../../../../re/CadCampaign20261204/SolidWorksCutSemantics/README.md) records 66 corrected first-operation labels, unchanged native source fields, 126 live dimensions and complete geometric comparisons. Unsupported records and native acceptance remain unqualified.
