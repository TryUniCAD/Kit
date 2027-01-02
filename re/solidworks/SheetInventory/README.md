# Saved drawing inventory controls

[Origins.json](Origins.json) binds the source paths and blobs at 354e443f662586f8104da3589f4f95f2d28275e7 to the original archive digests, the four observed stream digests and their reduced control digests. [WindowsInventory.json](WindowsInventory.json) records an offline export from the original documents with the public inspection entry point. The output JSON used UTF-8, two-space indentation, field order from the frozen records and no trailing newline. The runtime was Windows Python 3.13.0.

The [automation corpus reader](../../automation/Corpus.py) supplied the revision tree and size, prefix and SHA-256 checked blobs through `read_tree`, `open_blob_batch` and `read_pinned_blob`. The [document pipeline](../../automation/SolidworksReader.py) accepts part and assembly assets only. It has no drawing authoring, semantic inference, portable document or acceptance route. This inventory uses already documented fields. No inference or conversion receipt is claimed.

## Reduced controls

[SheetDictionary.json](SheetDictionary.json) records the six selected properties and matching dictionary names shared by all 12 source digests. The reduced controls omit the three parenthesized aliases. [WindowsViewInventory.json](WindowsViewInventory.json) identifies the follow-up Windows SDK export including each selected configuration ID. The source digests and all pre-existing JSON fields were unchanged.

The original files contain local profile paths. They remain outside this change. Each file in [Controls](Controls) is a small, deliberately incomplete research archive for the metadata inspection path only. Never open these derivatives in a CAD application or use them as writer material.

- Retain the native history stream and the definition prefix through the first runtime class descriptor plus the final ten trailer bytes. Omit all other definition content.
- Keep the sheet and view keywords. Within sheets, keep only the paper size, scale numerator and denominator, and views. Clear document attributes.
- Keep the six sheet and view properties and their dictionary entries. Replace model directories in the view index with `C:\Models` and retain the saved file names.
- Serialize the selected XML with `EncodeNativeXml` and place the four streams in a version 4 research container. The saved names, scales, model links and paper measures remain observable. Five orientation and view-scale cases share one reduced payload. These inputs establish no orientation or view-scale coverage.

[Inspection contract](../../../Documentation/Changes/Solidworks/Inspection/Drawings/SolidworksSheetInventory.md)

## Native directory observations

[SavedDirectories.json](SavedDirectories.json) records the source digest, Header2 digest, file kinds, path checks and the zero-based inventory view indices that match each part. The input archive hashes are those verified by the pinned corpus run above. Each file was opened from that original set on Windows and its digest checked before use. The header records come from the existing typed header grammar, with the drawing identity documented by [the original directory observations](https://github.com/TryUniCAD/Kit/blob/2a5df64b86454ac01518b71bb97e57ca0205ef96/re/solidworks/records/DrawingArchiveDiscovery2026.md). There is no drawing inference or native acceptance worker in this pipeline.

[WindowsDrawingLinks.json](WindowsDrawingLinks.json) records the [directory join](../../../Documentation/Changes/Solidworks/Inspection/Drawings/SolidworksDrawingReferences.md) against those same original hashes. The linked JSON digest uses UTF-8, two-space indentation, native Unicode and record order with no trailing newline. The prior fields digest uses the same encoding for just the inventory after dropping FormatPath from each sheet. All 12 match WindowsViewInventory.json. Private path strings have been left out of the committed observations. Reduced controls omit Header2. The integration cases add independent synthetic directories in memory.

## Saved display pairs

The [3.13.0](WindowsViewPositionsClassic.json) and [3.14.6](WindowsViewPositionsModern.json) observations use the 12 original drawings verified against Origins.json. The reduced controls lack the display stream. For each original, compare the SHA-256 of the supplied file and uncompressed display stream, then serialize the [placement result](../../../Documentation/Changes/Solidworks/Inspection/Drawings/SolidworksViewPlacements.md) and its inventory separately with Python dataclass field order, UTF-8, native Unicode, two-space indentation and no trailing newline. The committed records keep those hashes, sheet counts, placement fields and the names and sheet ratios for single-view drawings. They omit the paths in the complete SDK reports.

Compare each drawing's coordinates as a multiset so repeats count and ordering cannot confer identity. The two exports match the published coordinates and each other. Only the six single-view controls report an owner. The six remaining controls retain 15 separate positions. The scale3 sheet ratio is 2 and its view ratio is 3. No independent API dump establishes the index order for arbitrary drawings. The corpus tooling pins input bytes but has no drawing inference or native acceptance worker. This comparison uses published controls and covers stored values only.

## Single view frames

The [3.13.0](WindowsDrawingFramesClassic.json) and [3.14.6](WindowsDrawingFramesModern.json) observations cover the six single-view originals in the display-pair set. Recheck each source SHA-256 against Origins.json. The records include the uncompressed definition digest and hashes of the complete [frame and inventory](../../../Documentation/Changes/Solidworks/Inspection/Drawings/SolidworksDrawingFrames.md) using the same dataclass serialization as the display pairs. Neither full report nor a model path is embedded here.

The [authored orientations](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/re/tooling/harness/AuthorOrient.vbs), [scale](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/re/tooling/harness/AuthorScale.vbs) and [large-sheet](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/re/tooling/harness/AuthorLargeSheet.vbs) controls use the same model. The latter two request front. Its [saved centre](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/re/solidworks/records/RecentOracleRuns.md#L121-L167) is (0.0185, 0.016, 0.0045) m. The expected sheet centres are (1.1, 0.4) m for the large sheet and (0.11, 0.23) m otherwise. The saved view scale is 3 for scale3 and 2 otherwise.

Compare the six matrices with the published front, right, top and isometric bases. Compute the sheet coordinates of the origin, model centre, both box extremes and the three positive one-millimetre axis points using those reference columns. Both runs agree on all source hashes, frames and projections. These calculated comparisons do not constitute fresh API measurements. The pinned corpus tools lack a drawing inference and native acceptance worker.

## Named segments

The [3.13.0](WindowsDrawingEdgesClassic.json) and [3.14.6](WindowsDrawingEdgesModern.json) observations cover the 12 originals pinned in Origins.json. They record the SHA-256 of each drawing, vertex data and earlier inventory. Successful inspections also include the digest of the complete [edge result](../../../Documentation/Changes/Solidworks/Inspection/Drawings/SolidworksDrawingSegments.md) with the same encoding as the frame observations. The committed records omit the external file paths.

Compare counts and initial coordinates for all nine [published view controls](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/tests/convert/solidworks/drawing/SolidworksDrawingTests.py#L442-L481) in standard, projected and angled. The large and minimal inventories survive but the required named blocks do not. In the five single-view successes, project each model endpoint independently using the earlier stored orientation, scale and centre. For scale3 the projected extremes leave 0.004318 m on all sides of the recorded outline, consistent with the [authoring evidence](https://github.com/TryUniCAD/Kit/blob/354e443f662586f8104da3589f4f95f2d28275e7/re/solidworks/records/RecentOracleRuns.md#L210-L222). This is a comparison for one control. The isometric Y margins differ.

The pinned source procedure supplies the original bytes. The drawing path has no automated inference or licensed acceptance worker. The recorded segments establish neither persistent source-edge identity nor rendering parity.

## Label framing

The Windows SDK exported the same pinned drawings at `246ab24072c1cedb9a43ae92811e6af51bee0bfb` and `5900cab166b0b4589516d9eed3541ad6735696ff`. For each block, take the UTF-16LE encoding of the model instance, an at sign and the view name together. Compare all bytes at the stored name offset. Decode the preceding four bytes with the short wide string grammar and compare the reported end with the actual byte extent. The following two bytes were zero in all 18 cases. The observation establishes a supported profile for these controls. Other encodings and longer markers remain open.

On Python 3.13.0 and 3.14.6 every input digest, uncompressed vertex digest, prior inventory, model block and projection matched the published records above. Both revisions retained the large and minimal refusals. No SOLIDWORKS process was involved.
