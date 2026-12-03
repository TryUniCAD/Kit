<!--
SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin

This SPDX license identifier and copyright notice must not be
removed, altered, or obscured. Doing so is a material breach of
the PolyForm Strict License 1.0.0 and voids all licenses granted
to you under it immediately and permanently.
-->

# Consolidated partition decoder extraction

This local extraction targets existing PR #340 and combines #340, #343 and #345 on main `7d9391ade6c518b542bfadc59e4f3b1ad5841fd2`. It excludes aggregate #121 and unrelated PRs. Historical findings, dates, source revisions, evidence bytes and original outcomes remain historical; their links to separate delivery PRs describe the original work. Consolidated delivery is the bounded decoder and research scope of PR #340. No fresh native acceptance, general losslessness or writer qualification is claimed.

## Source accounting

The manifests below enumerate every feature-specific source delta using each actual merge base. Generated planning views are regenerated from combined source inputs rather than copied. Every other source path is present. Main ownership behavior is retained: the public vertex compatibility comparison uses the bound BREP body's actual design identity, and imports follow main's Adapter and SavedBody locations. ReadXmtNodeMut delegates the same bounded typed record logic through ReadXmtShapeMut, including the binary class 84 treatment and array limit.

### PR #340

Head `637f9de579df5772455fbb285d631bdb68d5412a`; merge base `2a7fb7d288f489aae6ae5ff941023f12e6f7220e`; 63 source paths.

- `Documentation/Changes/Solidworks/Archive/Partition/SolidworksActivePartitionVertexBoundaries.md` — adapted for main or composed source edits.
- `Documentation/Changes/Solidworks/Archive/Partition/SolidworksAttributedActivePartition.md` — adapted for main or composed source edits.
- `Documentation/Gotchas/Conversion/Solidworks/Archive/Partition/Topology/DerivedShellsCanHideAlternateFaceAttachments.md` — adapted for main or composed source edits.
- `Documentation/Gotchas/Conversion/Solidworks/Archive/Partition/Topology/FaceSenseMustAgreeWithDirectedRing.md` — adapted for main or composed source edits.
- `Documentation/Planning/Generated/BoardData.js` — regenerated.
- `Documentation/Planning/Generated/BoardData.json` — regenerated.
- `Documentation/Planning/Generated/Claims.jsonl` — regenerated.
- `Documentation/Planning/Generated/Manifest.json` — regenerated.
- `Documentation/Planning/Generated/Tasks.jsonl` — regenerated.
- `Documentation/Reference/Research/AutomationSteps.md` — adapted for main or composed source edits.
- `re/solidworks/Fixtures/PartitionAttributes/Manifest.json` — byte preserved.
- `re/solidworks/Fixtures/PartitionAttributes/P03ActivePartition.bin` — byte preserved.
- `re/solidworks/Fixtures/PartitionVertices/FiveLine.SLDPRT` — byte preserved.
- `re/solidworks/Fixtures/PartitionVertices/FiveLine.json` — byte preserved.
- `re/solidworks/Fixtures/PartitionVertices/FourLine.SLDPRT` — byte preserved.
- `re/solidworks/Fixtures/PartitionVertices/FourLine.json` — byte preserved.
- `re/solidworks/Fixtures/PartitionVertices/Manifest.json` — byte preserved.
- `re/solidworks/records/SolidworksCurrentFinOrientation2026.md` — byte preserved.
- `re/tooling/sw2026/attributed_read/AdapterBoundary.py` — adapted for main or composed source edits.
- `re/tooling/sw2026/attributed_read/CheckAttributedFaults.py` — adapted for main or composed source edits.
- `re/tooling/sw2026/attributed_read/CheckAttributedRead.py` — adapted for main or composed source edits.
- `re/tooling/sw2026/attributed_read/MutateAttributed.py` — adapted for main or composed source edits.
- `re/tooling/sw2026/vertex_read/CheckPublicVertexRead.py` — adapted for main or composed source edits.
- `re/tooling/sw2026/vertex_read/CheckVertexCase.py` — adapted for main or composed source edits.
- `re/tooling/sw2026/vertex_read/CheckVertexFaults.py` — adapted for main or composed source edits.
- `re/tooling/sw2026/vertex_read/FixtureGeometry.py` — adapted for main or composed source edits.
- `re/tooling/sw2026/vertex_read/MutateVertexInputs.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Archive/Partition/Current/Attributed/AttributedNullFields.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Archive/Partition/Current/Attributed/AttributedRefs.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Archive/Partition/Current/Attributed/AttributedShapes.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Archive/Partition/Current/Attributed/CheckActiveRefs.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Archive/Partition/Current/Attributed/ReadActiveRows.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Archive/Partition/Current/CheckCarrier.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Archive/Partition/Current/CheckFinLinks.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Archive/Partition/Current/CheckPointRow.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Archive/Partition/Current/CheckRankRows.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Archive/Partition/Current/CheckTopoRows.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Archive/Partition/Current/CheckUsedRanks.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Archive/Partition/Current/CheckUsedRows.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Archive/Partition/Current/ReadVertexRow.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Archive/Partition/Current/ReadVertexRows.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Archive/Partition/Current/ReadVertexTable.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Archive/Partition/ReadXmtNodeMut.py` — byte preserved.
- `src/convert/adapters/solidworks/Archive/Partition/ReadXmtShapeMut.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Core/Partition/ActivePartition.py` — byte preserved.
- `src/convert/adapters/solidworks/Core/Partition/Current/Attributed/AttributedSlots.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Core/Partition/Current/Attributed/CheckActiveBody.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Core/Partition/Current/Attributed/CheckActiveFins.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Core/Partition/Current/Attributed/CheckFacePlanes.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Core/Partition/Current/Attributed/CheckFreeTrims.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Core/Partition/Current/Attributed/CheckOwnedAttrs.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Core/Partition/Current/Attributed/CheckOwnedLines.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Core/Partition/Current/Attributed/CheckOwnedTrim.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Core/Partition/Current/Attributed/CheckVertexFins.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Core/Partition/Current/Attributed/ReadActiveSolid.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Core/Partition/Current/Attributed/ReadAttrDefs.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Core/Partition/Current/Attributed/ReadAttrValues.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Core/Partition/Current/Attributed/ReadEdgePoints.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Core/Partition/Current/Attributed/ReadFaceAttrs.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Core/Partition/Current/ReadActiveModel.py` — adapted for main or composed source edits.
- `src/convert/adapters/solidworks/Core/Partition/Current/ReadShadowModel.py` — adapted for main or composed source edits.
- `tests/Convert/Solidworks/Partition/AttributedActiveTests.py` — adapted for main or composed source edits.
- `tests/Convert/Solidworks/Partition/CurrentVertexTests.py` — adapted for main or composed source edits.

### PR #343

Head `9a67cc0a859e9ad27840b70f11e503b185807aba`; merge base `637f9de579df5772455fbb285d631bdb68d5412a`; 16 source paths.

- `Documentation/Changes/Research/Solidworks/SolidworksSavedTrimmedCurveResearch.md` — adapted for main or composed source edits.
- `Documentation/Gotchas/Research/Readers/SolidWorksVendor/MatchingEndpointsLeaveCarrierOwnershipOpen.md` — adapted for main or composed source edits.
- `Documentation/Planning/Generated/BoardData.js` — regenerated.
- `Documentation/Planning/Generated/BoardData.json` — regenerated.
- `Documentation/Planning/Generated/Claims.jsonl` — regenerated.
- `Documentation/Planning/Generated/Manifest.json` — regenerated.
- `Documentation/Planning/Generated/Tasks.jsonl` — regenerated.
- `Documentation/Reference/Research/AutomationSteps.md` — adapted for main or composed source edits.
- `re/solidworks/TrimmedCarrier/InspectLegacyVertexBoundary.py` — adapted for main or composed source edits.
- `re/solidworks/TrimmedCarrier/InspectTrimmedCarrier.py` — adapted for main or composed source edits.
- `re/solidworks/measurements/2026/TrimmedCarrier/Boundary.json` — byte preserved.
- `re/solidworks/measurements/2026/TrimmedCarrier/Geometry.json` — byte preserved.
- `re/solidworks/measurements/2026/TrimmedCarrier/LegacyVertices.json` — byte preserved.
- `re/solidworks/measurements/2026/TrimmedCarrier/LoaderDescriptor.json` — byte preserved.
- `re/solidworks/measurements/2026/TrimmedCarrier/LoaderTransfer.json` — byte preserved.
- `re/solidworks/records/SavedTrimmedCarrierBoundary.md` — adapted for main or composed source edits.

### PR #345

Head `c1a14e3f2cc9c751adb44fb21e28d4dc468ca0e0`; merge base `d57ebb378c7f7e0e55617ca68a0b79a0622458b6`; 13 source paths.

- `Documentation/Changes/Research/Solidworks/SolidworksSavedActiveOwnerResearch.md` — adapted for main or composed source edits.
- `Documentation/Gotchas/Research/Readers/SolidWorksVendor/SavedVertexFinListsCanReverseSurfaceRotation.md` — adapted for main or composed source edits.
- `Documentation/Gotchas/Research/Readers/SolidWorksVendor/SavedVerticesCanCarryAutomationAttributes.md` — adapted for main or composed source edits.
- `Documentation/Reference/Research/AutomationSteps.md` — adapted for main or composed source edits.
- `re/solidworks/ActiveOwner/CheckLowerTypedGeometry.py` — adapted for main or composed source edits.
- `re/solidworks/ActiveOwner/CheckVertexAttributes.py` — adapted for main or composed source edits.
- `re/solidworks/ActiveOwner/WalkKnownLayouts.py` — adapted for main or composed source edits.
- `re/solidworks/measurements/2026/ActiveOwner/Boundary.json` — byte preserved.
- `re/solidworks/measurements/2026/ActiveOwner/LoaderDescriptor.json` — byte preserved.
- `re/solidworks/measurements/2026/ActiveOwner/LoaderPointers.json` — byte preserved.
- `re/solidworks/measurements/2026/ActiveOwner/LowerGeometry.json` — byte preserved.
- `re/solidworks/measurements/2026/ActiveOwner/VertexAttributes.json` — byte preserved.
- `re/solidworks/records/SavedActiveOwnerBoundary.md` — adapted for main or composed source edits.

## Necessary parent prerequisites

Only the following missing modules and callback plumbing were taken from #121 base `2a7fb7d288f489aae6ae5ff941023f12e6f7220e`. Existing main dependencies and fixtures remain authoritative. LocalWrite supplies the mutation/refusal research harness; BodyTree and its readers prove complete active topology for attributed reading. ReadXmtArrayMut propagates the scoped value decoder used by ReadXmtShapeMut. No full SDK, research tree or parent history is copied.

- `src/convert/adapters/solidworks/Archive/Partition/LocalWrite/WriteXmtNodeMut.py` — origin `5f730aea01ccfaaf05594e4acf8cddaf68ea0cc7`.
- `src/convert/adapters/solidworks/Archive/Partition/LocalWrite/GetXmtField.py` — origin `d359ff78aef2de373e5bc989d51a26e912918902`.
- `src/convert/adapters/solidworks/Archive/Partition/LocalWrite/PutXmtValueMut.py` — origin `d359ff78aef2de373e5bc989d51a26e912918902`.
- `src/convert/adapters/solidworks/Archive/Partition/LocalWrite/LocalXmtProfile.py` — origin `492f4f40bfdbecb5c3cdc7a964c96f851be523d7`.
- `src/convert/adapters/solidworks/Core/TypedResolved/BodyNames/ReadBodyLoop.py` — origin `b7180a83652da829b9d2ab83a2650fe98f2d199c`.
- `src/convert/adapters/solidworks/Core/TypedResolved/BodyNames/ReadBodyTree.py` — origin `b7180a83652da829b9d2ab83a2650fe98f2d199c`.
- `src/convert/adapters/solidworks/Core/TypedResolved/BodyNames/BodyTree.py` — origin `b7180a83652da829b9d2ab83a2650fe98f2d199c`.
- `src/convert/adapters/solidworks/Archive/Partition/ReadXmtArrayMut.py` — origin `61323f1c6dc4c6f939931f17093f1e2b3c1a45ad`.

## Validation and evidence limits

- Public CurrentVertexTests and AttributedActiveTests: 2 passed. Includes six public cases, five retained legacy successes, vertex/attribute mutation refusals and zero native launches.
- Complete selected Partition, SavedPartMvp and Core/ConstrainedBossBrep directories: 31 passed in 17.68 seconds.
- Absolute PYTHONPATH points at this checkout. The temporary environment's editable path was corrected to this checkout before isolated subprocess tests; their candidate-root assertions pass.
- Scoped Black, Ruff, steering and Mypy pass. Scoped Pyright reports zero errors and zero warnings; the existing config emits three unrecognized-setting notices with the installed version.
- Planning regenerated from composed sources; full path policy and final freshness checks run separately.
- Maintained InspectTrimmedCarrier and WalkKnownLayouts commands import successfully and reject a substituted FourLine source at the exact source SHA guard. This proves refusal only. The required saved derivative `dcea552fa4751563c124fb1dc571f3e0b36c0ce37ce39610b45f7717d8687115` is absent from this checkout and the 2136 temporary SLDPRT fixtures searched.
- CheckLowerTypedGeometry imports successfully but rejects the committed Boundary JSON at its exact private walk SHA guard (`3519ddfafa1ef3cebb86f479719acb944ca36d5eb97438f384b6c1d29c75b967`). The required raw native receipt `800b853bde09fd171487262ab0d1f49e73a621c500435895c281908bdc0153d0` is separate from the published lifecycle summary. No fresh geometry replay is claimed.
- Historical descriptor, transfer, boundary, attribute and lower-geometry reports remain byte preserved. Full native lossless translation and writer acceptance require separate native evidence and are outside this bounded delivery.
- No push, PR edit, review request or remote merge was performed. Hosted checks/reviews have not run for this local extraction.
