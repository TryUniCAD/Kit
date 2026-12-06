# Bounded angle-distance chamfer authoring

Task `A08c-ChamferAngleDistance` is active, owned by Codex on
`codex/catalogue-chamfer-builder`, based on ready fillet source
`f91ee72f2e2eb3576ee28957d1f320ac93016c0b` (PR #492).
Delivery is [draft PR #495](https://github.com/TryUniCAD/Kit/pull/495), stacked on PR #492. Dependencies are PR #492's validated semantic
block-edge selector and written seed, the written `chamfer-angle-distance` recipe,
the typed chamfer API, shared owned capture lifecycle and an exclusive native window.
No native action is authorized by this record.

## Scope and ownership

The unique vertical edge at maximum width/depth of the generated 40 by 20 by 10 mm
block is selected from semantic endpoints, not captured topology IDs. Distance is
the only written driving parameter; angle is fixed to 45 degrees. The proposed
qualification domain 0.5 through 5 mm has measured boundary and held-out
cases in the exact composed-source desktop evidence below; broader generality remains open. Baseline 2 mm has the written 3 mm edit.
Independent triangular removal predicts 7980 and 7955 mm³, with the removed
triangle centroid at (40-d/3,20-d/3,5). Other angles/modes/selections remain refused.
Qualification-only routing preserves discovery/holdout reservations and fillet behavior.

Ownership was refreshed before selection: PR #240 at
`559f3b74d68ab988ef0d2cc32fa8e7898d68afd3` owns SDK cold equal-/two-distance
chamfer modes. This task adds the missing angle-distance catalogue API builder;
it does not change that PR's writer/reader or borrow any recorded payload.
No existing scoped catalogue builder claim was found in the registers or live PRs.

## Typed API and verification

Creation uses `IFeatureManager.InsertFeatureChamfer` with angle-distance type 1,
45 degrees and explicit zero option bits. Native definition/readback/edit uses
`IChamferFeatureData2`, selection access and `ModifyDefinition`. The strict verifier
checks actual type/angle/distance/edge/flags, named driving seed/body, independent
material moments, edit/restore and the complete saved-part readback roster.
There is no new constants assembly runtime reference.

- [Chamfer creation](https://help.solidworks.com/2024/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IFeatureManager~InsertFeatureChamfer.html)
- [Chamfer types](https://help.solidworks.com/2025/English/api/swconst/SolidWorks.Interop.swconst~SolidWorks.Interop.swconst.swChamferType_e.html)
- [Typed definition members](https://help.solidworks.com/2021/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IChamferFeatureData2_members.html)
- [Angle property](https://help.solidworks.com/2017/English/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SolidWorks.Interop.sldworks.IChamferFeatureData2~EdgeChamferAngle.html)
- [Selection access](https://help.solidworks.com/2024/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IChamferFeatureData2~AccessSelections.html)

[CompilerProof.json](CompilerProof.json) records the real full-source interop
compiler pass in 2.96 seconds without an application. The initial compile failed
because GetIsFlipped requires an entity. [MethodSignatures.json](MethodSignatures.json)
retains reflection-only public metadata for that method and the distance getter/
setter, bound to interop SHA `423c0fd109006a13700a7b4703b56200ccde38552c96c327af371921408d7477`
and build 34.4.1.1011. Native readback now supplies its one selected edge.

[IntegrationProof.json](IntegrationProof.json) records 94 passing compiler,
refusal, registry, planner, edit/variant and existing fillet selector compatibility
checks in 135.69 seconds. No native application or decoder process ran.
The static documentation writer's initial locale-encoding failure is a tooling
setup error; explicit UTF-8 writing restored the task-owned document before delivery.

[Cases.json](Cases.json) proposes the .5/5 mm boundaries, written 2-to-3 mm edit
and held-out 2.75 mm distance. [NativeEvidence.md](NativeEvidence.md) records the completed composed-source
research desktop proof: four native-verified cases, 16 saved archives, 40 typed
witnesses and eight planned forced exits. All four decodes remain unresolved.
The parent owned all native execution in a fresh pinned run.

The bounded process and composed native research stages have retained receipts.
Delivery still requires current-head CI and configured review approval. Product CAD acceptance, portable semantics and
full family coverage remain unfinished. Original 62-case and fillet source427
captures/stores remain immutable.
