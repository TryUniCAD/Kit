# Generated keyword name and native traversal discrepancy

Status: bounded native inventory distinction measured. Portable qualification and object 19's general semantic role remain unresolved.
No production acceptance is established.

## Task boundary

| Field | Value |
| --- | --- |
| Task | NativeInventoryMismatch |
| Owner | codex/native-inventory-mismatch |
| Scope | Explain the reader-only `Exploded Views 19` label and measure the bounded native inventories |
| Dependency | Accepted capture report and deterministic replay identified below |
| Delivery | [PR #470](https://github.com/TryUniCAD/Kit/pull/470); no production reader or catalogue capture behavior changes |
| Exit condition | Record the generated-name cause and measure the remaining native inventory distinction |
| Bounded result | Exact unique native feature inventory reproduced; generated label absent from both UI panes and exploded-view inventory |
| Remaining requirement | Recover object 19's general vendor semantics before promoting a rule or changing source preservation |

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

The successful probe below reproduces the original unique feature inventory and measures the other requested inventories.
Confidence: **not found** for object 19's general vendor semantic role.
The evidence supports neither deleting the keyword object nor adding an invented native node.
Retain `missing_native_name`, `complete_inventory_comparison: not_established`, and portable qualification as unresolved.

Refuted: the unmatched label is a nonempty source keyword `Name` value.
Refuted for the measured source and API inventories: the original native capture omitted a unique feature observed by the new traversal.
Unproven: the reader invented an object absent from the source.

## Bounded probe usage

The parent task owns the SOLIDWORKS oracle. No competing native process was started for this investigation.
The parent inspected the exact source hash above in a fresh read-only session.
The probe records `FirstFeature`/`GetNextFeature`, the `FeatureManager.GetFeatureTreeRootItem2` tree, and configuration exploded-view names.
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
The repaired probe completed successfully in the parent-owned session, as recorded below.
Invoke it with 64-bit Windows PowerShell 5.1 in STA mode, the trusted runtime root, the pinned bundle path, an unused output directory, and exact-build installation paths:

```powershell
powershell.exe -NoProfile -STA -File re/solidworks/CatalogueEvidence/ProbeNativeInventory.ps1 `
  -ToolRoot <trusted-runtime-checkout> -BundlePath <accepted-bundle-object> `
  -OutputDirectory <unused-output-directory> -InteropAssembly <matching-interop-dll> `
  -ExecutablePath <registered-SLDWORKS-exe>
```

Add `-CompileOnly` to validate the existing dependency compilation without extracting or opening a source.
Use the existing capture pipeline and retain its receipts for any later qualification claim.
These observations establish only the stated source and inventory boundary, not complete reader semantic correctness.

The vendor documents [UI tree traversal](https://help.solidworks.com/2024/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ITreeControlItem.html) separately from [part exploded-view APIs](https://help.solidworks.com/2024/english/api/sldworksapi/solidworks.interop.sldworks~solidworks.interop.sldworks.ipartdoc_methods.html).

## First probe failure and repair

The parent ran the first probe with script SHA-256 `3bea28e2d2f1be7c5463d294cdd96243777251ac86dd99400a128ed769d0f24e`.
The script is retained in commit `acf181f5a57e62c34b22a044d34f2020a32d03c0`.
It failed at PowerShell's first direct `$Application.GetDocumentCount()` call with `TYPE_E_ELEMENTNOTFOUND` (`0x8002802B`).
The stack identifies PowerShell `GetITypeInfoFromIDispatch` discovery, before any source-open call.
The retained [failed receipt](PowerShellDiscoveryFailure.json) has SHA-256 `8f4f7f92b3d227b1e38392d9b771ea27c3112353c99aa6269f7639d9c10efe51`.
It identifies PID 34344, creation time `134408847682893513`, forced cleanup, observed exit, and an unchanged source hash.
No inventory observation can be inferred from this failed attempt.

The repaired [typed reader](NativeInventoryRead.cs) invokes COM members through the installed interop interfaces, as the existing capture tooling does.
PowerShell handles only owned-process control, file hashes, and the plain dictionary receipt.
The wrapper records both its own hash and the typed reader's hash.
Compilation against the exact registered build passed without starting SOLIDWORKS.

## Successful typed native observation

The parent ran the repaired probe on 2026-12-04 and observed exit code zero.
The retained [native receipt](NativeInventoryObservation.json) has SHA-256 `9368fece7f3a4aa0b89572256ef3cc2e473d82a6622d9ab79a3e0730ea892001`.

| Measurement | Observed value |
| --- | --- |
| Trusted tooling revision | `0f151e86505684667b610f03a4f25ca50dbb7fd9` |
| Wrapper SHA-256 | `588c44005c536e21bbd4c43fa8a743385240ac89339e67a76b403f1db0c29c4b` |
| Typed reader SHA-256 | `d6269e9901f697c06bf069cf5371a8131728094a48159702c86735ec85bf3c60` |
| Owned process | PID `9456`, creation time `134408853418254382` |
| Source open | Read-only, zero errors, zero warnings |
| Feature occurrences | 26 |
| Unique name/type pairs | 25, exactly equal to the original bound report |
| UI panes | Both roots available; 11 nodes in each pane |
| Default configuration exploded views | Count 0, names empty |
| Source unchanged | True |
| Forced owned cleanup and observed exit | Both true |
| Normal exit requested | False |
| Portable completion and native acceptance | False and `not_established` |

The extra native occurrence is `RecipeProfile`, returned both at the top level and beneath `RecipeFeature`.
The catalogue's existing name/type deduplication explains its 25-node count.
Comparing the two unique name/type sets produces no differences.
Neither new native feature inventory nor either UI pane contains `Exploded Views` or `Exploded Views 19`.
The part exploded-view API independently reports no exploded views in the only configuration, `Default`.

Bounded conclusion: the original capture did not omit a unique feature observed by this probe.
The reader-only name is generated from the source's unnamed keyword metadata, rather than a stored native feature name.
The measured absence is consistent with an empty metadata placeholder, but does not prove that classification across documents or versions.
No production parser or capture change is justified by this evidence alone.
Preserve the keyword object, the name-presence discrepancy, and every unresolved portable requirement.
There is no claim of target output loadability, geometry equivalence, editability, or complete conversion acceptance.

## Review repair after native measurement

The exact measured typed helper is retained in commit `60bb86e591b7222fb8d1af1931b95d024480ae5d`.
Code-quality review requested specific exception catches in place of its two broad catches.
The final helper narrows those catches to expected COM, interop, argument, and explicit guard failures.
Unexpected failures still reach the PowerShell wrapper's receipt and verified owned-process cleanup boundary.
No native read, traversal, source custody, or process ownership operation changed.
Compilation of the final helper against the registered exact-build interop passed without starting SOLIDWORKS.
The recorded native run applies to the measured helper hash above, not to an unexecuted final-helper native run.
No further native run or broader acceptance is claimed for this exception-only repair.
