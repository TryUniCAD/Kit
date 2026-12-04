# Generated keyword name and native traversal discrepancy

Status: unresolved native inventory qualification. No production acceptance is established.

## Task boundary

| Field | Value |
| --- | --- |
| Task | NativeInventoryMismatch |
| Owner | codex/native-inventory-mismatch |
| Scope | Explain the reader-only `Exploded Views 19` label and prepare a bounded native inventory probe |
| Dependency | Accepted capture report and deterministic replay identified below |
| Delivery | [PR #470](https://github.com/TryUniCAD/Kit/pull/470); no production reader or catalogue capture behavior changes |
| Exit condition | Record the generated-name cause and measure the remaining native inventory distinction |
| Remaining requirement | Establish whether keyword object 19 represents an API-visible node, another inventory, or an empty placeholder |

## Evidence identity

The immutable object store is `.rescratch/SolidworksCatalogueFresh20261204/Catalogue/Store` relative to the repository checkout.

| Artifact | Identity |
| --- | --- |
| Source filename | `extrude-offset-start-solidworks-baseline-a.SLDPRT` |
| Source SHA-256 | `46064cd7d7c5f66ae732df7e55512069fc504e9f9dc643dd044e06e26e32d0eb` |
| Accepted capture result | `89943ca56e6e28c8989be85d4686f5ac7f69b6a74fb08e84b60a8f49d9ea1a0b` |
| Report SHA-256 | `ce32d0f252a794f10162c3eb6e74bd6d3831e04aefd95aa70e06938db9a0b8ff` |
| Bundle SHA-256 | `4bed216542609130fd883c4fbf9ccc688abdf687d54f790afaf352f93367a430` |
| Reader revision | `734bdc6c3236733cab1feb4538a53979e1f9902f` |
| Replay result | `.rescratch/NativeCaptureEvidenceBinding/.rescratch/ReplayFixed/Session0000/result.json` |

The replay binds the source to the accepted bundle and report. It reports 26 reader timeline nodes and 25 native feature nodes.
All 25 other reader timeline names occur in the native traversal. The single name-presence discrepancy is at `/feature_timeline/$tuple/23/name`.
The comparison scope is `reader_name_presence_only`, not complete inventory equivalence.

## Confirmed reader behavior

On 2026-12-04, an offline public-reader inspection verified the bundle and source SHA-256 values before reading the source.
It used Python 3.14.6 and `open_document` with strict SOLIDWORKS reading and both geometry inclusion options disabled.
The projected object has this data:

```json
{
  "name": "Exploded Views 19",
  "attributes": {
    "native_object_id": 19,
    "native_type": "Exploded Views",
    "xml_tag": "Feature",
    "native_properties": {
      "id": "19",
      "Name": "",
      "Type": "Exploded Views"
    }
  }
}
```

[`Native.py`](../../../src/convert/adapters/solidworks/Core/Native.py) uses the keyword name, then the native name record, then a generated type-and-id label.
The keyword-only object vocabulary explicitly includes `(19, "", "Exploded Views")`.
[`Adapter.py`](../../../src/convert/adapters/solidworks/Core/Adapter.py) retains the keyword attributes in `FeatureStep.attributes.native_properties`.
Thus `Exploded Views 19` is a generated display label, not a stored source name.
This finding confirms Kit behavior only; it does not confirm the vendor meaning of object 19.

## Native observation and unresolved meaning

The bound report records one solid body, zero surface bodies, volume `10400.000000000002 mm3`, and center of mass `(20, 13.000000000000002, 10) mm`.
It records no open errors or warnings. These are source measurements, not conversion-output acceptance.

The native feature list contains no node named `Exploded Views 19` and no `Exploded Views` node.
The catalogue program measures nodes returned by `Features(Document)`.
The report does not establish that this feature inventory includes every keyword metadata object or configuration-manager item.

Confidence: **not found** for object 19's native inventory membership and semantic role.
The evidence supports neither deleting the keyword object nor adding an invented native node.
Retain `missing_native_name`, `complete_inventory_comparison: not_established`, and portable qualification as unresolved.

Refuted: the unmatched label is a nonempty source keyword `Name` value.
Unproven: the native capture skipped a real feature.
Unproven: the reader invented an object absent from the source.

## Next bounded native check

The parent task owns the SOLIDWORKS oracle. No competing native process was started for this investigation.
After the active capture finishes, inspect the exact source hash above in a fresh read-only session.
Record `FirstFeature`/`GetNextFeature`, the `FeatureManager.GetFeatureTreeRootItem2` tree, and the active configuration's exploded-view names.
Keep the inventories separate, with node type and name, rather than normalizing generated labels into source names.
The prepared [owned-session probe](ProbeNativeInventory.ps1) records these inventories separately.
It uses the trusted runtime's existing `Start-OwnedSolid`, `SolidOwner.AttachOwned`, and shared oracle mutex.
It verifies the exact bundle and source hashes above and extracts only the fixed source member into an unused output directory.
It opens that copy read-only and records non-deduplicated features and subfeatures, UI panes 0 and 1, and exploded-view counts and names per configuration.
It retains the document open, verifies the owned PID, creation time, and executable, and force-stops only that process.
This follows the user's instruction to avoid native document-close crashes.
It checks the source hash again and records forced termination and observed process exit in `Inventory.json`.
It never saves or closes the source and never requests normal application shutdown.
It may show the owned application while measuring the UI tree.
Its research receipt is not an accepted controller capture or a portable qualification result.

PowerShell parser validation and compilation of the existing dependencies passed on 2026-12-04 without starting SOLIDWORKS.
The exact registered executable and matching interop report build `34.4.1.1011`.
The first native probe failed before opening the source, as recorded below.
The repaired probe's native inventories remain unmeasured. Its parent task retains exclusive oracle ownership.
Invoke it with 64-bit Windows PowerShell 5.1 in STA mode, the trusted runtime root, the pinned bundle path, an unused output directory, and exact-build installation paths:

```powershell
powershell.exe -NoProfile -STA -File re/solidworks/CatalogueEvidence/ProbeNativeInventory.ps1 `
  -ToolRoot <trusted-runtime-checkout> -BundlePath <accepted-bundle-object> `
  -OutputDirectory <unused-output-directory> -InteropAssembly <matching-interop-dll> `
  -ExecutablePath <registered-SLDWORKS-exe>
```

Add `-CompileOnly` to validate the existing dependency compilation without extracting or opening a source.
Use the existing capture pipeline and retain its receipts for any later qualification claim.
Until that evidence exists, neither capture completeness nor reader semantic correctness is established.

The vendor documents [UI tree traversal](https://help.solidworks.com/2024/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ITreeControlItem.html) separately from [part exploded-view APIs](https://help.solidworks.com/2024/english/api/sldworksapi/solidworks.interop.sldworks~solidworks.interop.sldworks.ipartdoc_methods.html).

## First probe failure and repair

The parent ran the first probe with script SHA-256 `3bea28e2d2f1be7c5463d294cdd96243777251ac86dd99400a128ed769d0f24e`.
The script is retained in commit `acf181f5a57e62c34b22a044d34f2020a32d03c0`.
It failed at PowerShell's first direct `$Application.GetDocumentCount()` call with `TYPE_E_ELEMENTNOTFOUND` (`0x8002802B`).
The stack identifies PowerShell `GetITypeInfoFromIDispatch` discovery, before any source-open call.
The private receipt is `KitNativeInventoryProbe/Inventory.json` under the operating-system temporary directory.
It identifies PID 34344, creation time `134408847682893513`, forced cleanup, observed exit, and an unchanged source hash.
No inventory observation can be inferred from this failed attempt.

The repaired [typed reader](NativeInventoryRead.cs) invokes COM members through the installed interop interfaces, as the existing capture tooling does.
PowerShell handles only owned-process control, file hashes, and the plain dictionary receipt.
The wrapper records both its own hash and the typed reader's hash.
Compilation against the exact registered build passed without starting SOLIDWORKS.
