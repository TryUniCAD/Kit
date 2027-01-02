# Inspect saved SOLIDWORKS drawing sheets and view references

Use [InspectSheets](../../../../../src/convert/adapters/solidworks/SheetInventory/InspectSheets.py) when you need an inventory without a SOLIDWORKS session or access to the linked models.

```python
from pathlib import Path
from convert.adapters.solidworks.SheetInventory.InspectSheets import InspectSheets

inventory = InspectSheets(Path("Layout.SLDDRW").read_bytes())
print(inventory.SourceDigest, inventory.CurrentSheet)
for sheet in inventory.Sheets:
    print(sheet.NameValue, sheet.WidthMetres, sheet.HeightMetres)
    print(sheet.ScaleNumerator, sheet.ScaleDenominator)
    for view in sheet.Views:
        print(view.NameValue, view.ModelPath, view.Description, view.ConfigId)
```

The immutable result preserves the saved keyword sequence. Use `SheetId` and `NameValue` for identification. Do not infer tab order from the sequence. `PaperSize` is the keyword description code. The scale belongs to the sheet. A view can use a different scale.

`ModelPath` holds the short keyword reference. `IndexedPath` holds the saved model path from the information property. The reader checks the base name, description, view and sheet association. It never follows either path. Treat both strings as untrusted input. A reference can refer to an unavailable model.

`ConfigId` and `Description` identify the selected configuration in the referenced model. Multiple views can use the same configuration. Both values must agree across the document, sheet and model list. See the [configuration field mapping](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/GeneratedFrontDrawing2026.md). Sheet scales are compared as exact decimals before conversion to public floating point values.

## Boundaries

The 2026 profile requires container version 4, model version 19000, history, a drawing document class and a schema-one drawing root with the documented trailer. It refuses competing part, assembly and Kit document streams. Decoded streams have a cumulative 128 MiB limit. Each of the two UTF-8 metadata streams has an 8 MiB limit.

The reader checks the unique named property values and their dictionary identifiers. It joins real sheets to saved paper rows by name. It checks the current sheet, the total, positive paper measurements, both scale terms and the document and sheet view indexes. See [sheet format rows](../../../../Gotchas/Conversion/Solidworks/Readers/Drawings/SheetFormatRows.md). Unsupported or inconsistent records raise `ValueError`. The current profile expects plain decimal measures and unambiguous fields separated by the native delimiters.

The inspection checks the root framing and the claimed metadata. It cannot certify the rest of the archive. It does not interpret body data, sheet formats, projection type, placement, annotation geometry, dimensions, editability or rebuild behavior. No drawing reader or writer is registered for conversion. [Standalone support boundaries](../../../../Reference/Operations/SupportMatrix.md) still apply.

## Evidence

The [configuration inventory](../../../../../re/solidworks/SheetInventory/WindowsViewInventory.json) from [the updated SDK](https://github.com/TryUniCAD/Kit/commit/b17f6dfe43ba21e216f5423a522f6a2e67f152a2) matched all previously exported fields on Windows. The 21 saved model references all selected `Default` with ID 0. No native drawing with a different configuration ID was observed. The [selector dictionary](../../../../Gotchas/Conversion/Solidworks/Readers/Drawings/SheetSelectorAliases.md) also contains three alternate labels absent from the reduced controls.

At [SDK revision 896ba5fcb208](https://github.com/TryUniCAD/Kit/commit/896ba5fcb20861ef730ff071fe21376c81c2fc49), a Windows Python 3.13 SDK export produced 12 JSON inventories with 14 sheets and 21 model references. The [receipt](../../../../../re/solidworks/SheetInventory/WindowsInventory.json) identifies each original and result digest. The export used [the 12 historical drawings](https://github.com/TryUniCAD/Kit/tree/354e443f662586f8104da3589f4f95f2d28275e7/re/solidworks/examples/Drawings). The original [authoring record](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/re/solidworks/records/RecentOracleRuns.md#drawing-fixtures) describes the 2026 SP5.2 controls. The export ran without a CAD application.

The [source and control inventory](../../../../../re/solidworks/SheetInventory/Origins.json) links the original Git blobs and stream digests to 12 privacy-reduced controls with eight distinct byte sequences. The [shared integration cases](../../../../../tests/Convert/Solidworks/Drawing) use only those derivatives. Candidate execution and independent native acceptance remain open.

The [historical sheet reader](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/src/convert/adapters/solidworks/drawing/Drawing.py), [view owner mapping](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/src/convert/adapters/solidworks/drawing/ViewBindings.py) and [drawing identity evidence](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/src/convert/adapters/solidworks/Drawing/Identity/DrawingIdentity.py) provide the field boundaries. [Research scope](../../../../../re/solidworks/SheetInventory/README.md) records how the inputs differ from native documents.
