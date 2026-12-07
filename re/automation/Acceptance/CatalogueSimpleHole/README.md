# Bounded simple-hole authoring

Task `A08c-SimpleHole` is active, owned by Codex on
`codex/catalogue-simple-hole-builder`, based on PR #495 source
`f2c3fd207380d74aaa493b1a40e7531af94c172f`. Delivery is [draft PR #498](https://github.com/TryUniCAD/Kit/pull/498),
stacked on PR #495. Dependencies are the written hole-simple
recipe, proven generated block seed, geometry-derived unique top-face selection,
pinned primary interop, strict parametric placement and exclusive native owner.

The written baseline is a 6 mm diameter, 5 mm deep flat-bottom hole at (10,10)
on the 40 by 20 by 10 mm block's top face, edited to diameter 8. The proposed
4 through 8 mm diameter interval remains provisional until controlled boundaries
and a held-out diameter are measured. Through-all is a written variation; the
118-degree drill point is explicitly unsupported by this simple-hole interface
and retains incomplete variation coverage. Qualification-only routing is required.

Typed creation uses SimpleHole2, with diameter/depth/type/edit readback through
ISimpleHoleFeatureData2. Hole placement comes from the semantic face selection
point, not a document-specific face ID or generic cut substitute. Its actual
implicit profile must be fully defined with driving center coordinates; native
capture must refuse if that contract cannot be demonstrated.

- [Simple-hole creation](https://help.solidworks.com/2015/english/api/sldworksapi/SOLIDWORKS.Interop.sldworks~SOLIDWORKS.Interop.sldworks.IFeatureManager~SimpleHole2.html)
- [Typed definition](https://help.solidworks.com/2024/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISimpleHoleFeatureData2_members.html)
- [Face selection point contract](https://help.solidworks.com/2024/English/api/sldworksapi/Insert_Sketch_Text_and_Hole_Example_CSharp.htm)

Ownership refresh found no scoped catalogue simple-hole builder. PR #476 owns
separate SDK semantic decoding, and PR #121 owns the broader native programme.
This task does not change those readers or borrow captured payloads.

Exit requires actual interop compiler/selector/refusal/planner compatibility,
controlled author/save/edit/restore/reopen/readback receipts, current-head CI and
configured approval. The repaired composed native retest qualifies four bounded cases; all decoded
archives remain unresolved and no portable CAD or production acceptance is claimed. Original 62, fillet427 and chamfer0309 evidence is immutable.

[CompilerSelectorProof.json](CompilerSelectorProof.json) records the real installed-interop compiler/selector pass in 3.56 seconds. [IntegrationProof.json](IntegrationProof.json) records 112 passing process checks in 149.74 seconds, including blind/through-all compiler guards, invalid-input refusals, registry/planner/controller compatibility and previous fillet/chamfer compiler/selector boundaries. Missing scratch-parent setup and duplicate-basename collection failures are retained; only new filenames were repaired. No CAD or decoder ran. These initial receipts precede the separately source-bound native retest below.

## First native pilot and strict repair

Source `823aa31e5323b0ed44e83c7c775b04c20f20c8d4` at `D:/KitRuns/SimpleHoleQualification20261205` saved20 archives, but all four native verdicts were rejected for profile region/area and no decoder ran. [NativeFailureAudit.json](NativeFailureAudit.json) retains the source/result/archive hashes, CLI1 interval229.9020531s and observed lifetimes. No crash or retry caused this rejection.

The observed circle area/radius/center/constraints are correct; the verifier used an extrusion-specific2-region rule where typed holes have1. Official identity is SketchHole, and explicit affected-body scope must be constructed/read rather than assuming an automatic flag. The repair keeps exact operation-specific counts and adds actual count/name evidence. [ProfileInputs.json](ProfileInputs.json) retains48 actual observations plus the existing accepted two-region extrusion control. [ReplayProfiles.py](ReplayProfiles.py) is a fresh-process conditional verifier regression with seven tamper refusals. It must preserve rejection of every old whole-native record that lacks the new scope witness. This input is a research control, never production writer data. The fresh repaired evidence is bound separately below.

[ProfileReplayProof.json](ProfileReplayProof.json) records48 actual conditional profile passes, the accepted two-region extrusion control and7 strict tamper refusals. All48 old whole-native records remain rejected for missing explicit affected-body evidence. [RepairProof.json](RepairProof.json) binds the actual interop compiler/verifier2-pass result in4.36s and the full113-check compatibility pass in158.02s to all four repaired runtime sources. This proves the process/component boundary; the separate ed830 retest below measures the new body-scope API behavior.

[RegionTypeProof.json](RegionTypeProof.json) is a separate exact-integer supplement: one actual-profile process check passed in0.53s, including Boolean and floating region-count refusals (9 tamper controls total). The113-check/compiler receipt remains bound to a6f40c2 and is not relabeled for this supplement; C# bytes are unchanged. Old whole-native records remain rejected; new native scope proof is bound to the ed830 retest below.

## Repaired native retest

[NativeEvidence.md](NativeEvidence.md) binds the fresh public-programme run to composed source ed830, four native-verified cases, 20 archives and 48 strict witnesses. [NativeAudit.json](NativeAudit.json) retains zero independent audit findings, 259 verified source pins, all ten owner lifetimes (including two failed attempts), and every raw unresolved decoder outcome. The accepted eight phase owners used planned force stops, not graceful exits. All four cases remain decode_unresolved and portable_complete false. Prior pending statements above describe the preserved earlier process/failure receipts; this retest does not relabel their revisions or verdicts. Discovery and unsupported written variants remain open. Current-head CI and configured approval are separate delivery gates.
