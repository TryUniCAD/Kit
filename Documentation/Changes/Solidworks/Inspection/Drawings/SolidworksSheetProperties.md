# Inspect saved sheet properties

Both [sheet inspection](SolidworksSheetInventory.md) and [part directory inspection](SolidworksDrawingReferences.md) expose the same saved sheet fields. They preserve the original keyword order, which can start with the current sheet. Sort a copy by the saved name index when the caller wants that ordering.

```python
from convert.adapters.solidworks.SheetInventory.InspectSheets import InspectSheets

inventory = InspectSheets(payload)
for sheet in sorted(inventory.Sheets, key=lambda item: item.NameIndex):
    print(sheet.NameIndex, sheet.NameValue, sheet.PaperLabel, sheet.CustomPropertyView)
```

| Field | Saved meaning |
| --- | --- |
| `NameIndex` | One-based position in `SW-All Sheet Names`. Both inspection functions always supply it. |
| `PaperLabel` | Text of the sheet's `PaperSize` keyword. The existing `PaperSize` field still carries its description code. |
| `CustomPropertyView` | Stored caption, independent of the model configuration and the application's effective property view. |
| `TemplateName` | Stored template text, separate from the external `FormatPath` reference. |

The two optional text fields distinguish [explicitly empty strings from missing elements](../../../../Gotchas/Conversion/Solidworks/Readers/Drawings/EmptyPropertyView.md). Preserve parsed whitespace. A real sheet must have at most one direct plain-text value for each supported keyword and exactly one paper size. Repeated, nested or structured values fail inspection. Format pseudo-sheets have no index or view ownership.

These fields are additive in serialized records. Treat saved template text as untrusted and potentially private. Neither reader opens the referenced file. The index establishes the saved list order only. This change adds no drawing conversion, rendering or editing route.

## Evidence

Windows SDK ccdb465c3bc8f63585bfaf26e0dee8655cf0df5c exported 12 saved drawings with 14 sheets and 21 views on Python 3.13.0 and 3.14.6. Both runtimes produced identical JSON digests for every drawing. Removing only the four new fields reproduced all 12 prior #1019 JSON digests. Both multi-sheet drawings retained index 2 before 1. Shared candidate execution is pending. No new SOLIDWORKS session, publication or native qualification.

The [classic report](../../../../../re/solidworks/SheetInventory/WindowsSheetPropertiesClassic.json) and [modern report](../../../../../re/solidworks/SheetInventory/WindowsSheetPropertiesModern.json) bind each export to an [original document](../../../../../re/solidworks/SheetInventory/Origins.json). The reports record only a digest for the template string. Compare `prior_fields` with `linked_json` in the [earlier export](../../../../../re/solidworks/SheetInventory/WindowsDrawingLinks.json). Eleven sheets paired `A_H` with `Default` and three paired `USER_SIZE` with an empty caption. These are observations only.

The [SDK cases](../../../../../tests/Convert/Solidworks/Drawing/SheetPropertyTests.py) cover the reduced controls, independent reordering of the name list, literal and missing fields, format exclusion and inconsistent ownership. The original drawing corpus is a regression set. The part and assembly research reader has no drawing acceptance route.
