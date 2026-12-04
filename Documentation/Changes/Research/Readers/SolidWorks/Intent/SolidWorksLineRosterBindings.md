# SOLIDWORKS line-roster bindings

Inline sketch line relations now resolve the saved handle through the complete line roster before obtaining its native line identity. Flagged leading members retain their index positions. Out-of-range selectors and unprojected target lines refuse; existing local-owner, handle flags, supported relation type and unique-identity checks remain required.

The prior reader indexed by native line ID. In 40 native thin extrusions, the sole line occupies roster slot 0 but has native ID 1, so a valid horizontal handle 0 failed. Earlier rectangle controls contain a flagged leading member, making their perimeter roster slots and native IDs coincide. The separate saved member-index order differs and must not replace the raw roster order.

[The source-bound process](../../../../../../re/CadCampaign20261204/SolidWorksThinSemantics/RosterRepair/README.md) records 40 corrected native relation bindings and 200 unchanged native scalar/geometry agreements. Existing core/sketch compatibility passed 315 cases with 54 optional-corpus skips; extent/reversal/body compatibility passed 28 more. Two complete native-archive negative cases refuse flagged and out-of-range targets. Focused formatting, steering and type checks accompany the handoff receipt.

This completes a bounded relation-binding repair. The full thin profile still refuses its unsupported sketch state. Thin specification grammar, neutral wall intent, body producer, same-family holdouts and full CAD acceptance remain unfinished. No private CAD archive or vendor software is published.
