# Bounded constant-radius fillet authoring

Task `A08c-FilletConstant` is active, owned by Codex on
`codex/catalogue-fillet-builder`, based on `734bdc6c3236733cab1feb4538a53979e1f9902f`.
Delivery is [PR #492](https://github.com/TryUniCAD/Kit/pull/492), separate from reserved-mode classification.
Dependencies are the written `fillet-constant` recipe, block/extrude authoring,
semantic topology selection, typed native fillet API, shared owned capture lifecycle
and an explicitly coordinated exclusive native window.

Scope is a symmetric circular constant-radius fillet on the unique vertical edge
at the maximum width/depth corner of the generated 40 by 20 by 10 mm seed block.
Endpoints are derived from semantic seed dimensions, with no captured topology IDs.
The comparison tolerance is 1e-9 m (1e-6 mm), the same absolute coordinate tolerance
used by the independent profile verifier. It is an explicit research comparison
precision, not a value fitted to a vendor save. Native API coordinates remain in
metres when display units change. The compiler-process selector fixture challenges
reversed/order-independent edges, half-tolerance and twice-tolerance offsets,
zero matches, duplicate matches and two near-coincident eligible edges.
The proposed bounded radius domain is 0.5 through 5 mm; baseline 2 mm and written
edit 3 mm are included. This domain is geometrically interior to the 20 mm minimum
cross-section extent. The bounded native roster is measured below; broader legality is not inferred.
Only XY and positive seed extrusion are proposed. Inch display and tangent
propagation off are explicit variants. Curvature-continuous profile is refused.
No automatic discovery admission is claimed before revision-bound native proof.

The native API contract uses `CreateDefinition(swFmFillet)`,
`ISimpleFilletFeatureData2.Initialize(swConstRadiusFillet)`, circular symmetric
profile, one marked semantic edge, `DefaultRadius`, and `CreateFeature`.
Editing uses selection access and `ModifyDefinition`; readback retains radius,
profile flags, propagation, selected edge geometry, feature dependency and health.

Typed API sources:

- [Simple fillet creation contract](https://help.solidworks.com/2022/english/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISimpleFilletFeatureData2.html)
- [Initialize signature](https://help.solidworks.com/2021/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISimpleFilletFeatureData2~Initialize.html)
- [Default radius](https://help.solidworks.com/2025/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.ISimpleFilletFeatureData2~DefaultRadius.html)

Exit requires exact-source compiler/process checks, selector ambiguity/missing-edge
refusal, held-out radius controls, native author/save/edit/restore/fresh-reopen
readback with independent volume and centre-of-mass predictions, complete shared
capture verification, current-head remote CI and configured review approval.
The native owner measured the bounded four-case roster on composed source427.
[NativeEvidence.md](NativeEvidence.md) binds that research-only desktop evidence.
No decoder resolution, discovery admission, portable qualification or production
conversion acceptance is claimed.
Original captures and the existing 62-case cohort remain immutable.

## Process evidence and measured native roster

At source `4962516b0b49cef6925412f3172b9631084fa64d`, the full-source native interop compiler and source-independent selector boundary
passed without starting an application. The complete bounded compiler/registry/
planner/edit/variant/refusal subset then passed 80 checks in 121.77 seconds.
[ProcessProof.json](ProcessProof.json) retains exact source hashes, commands and
the initial missing basetemp-parent setup error. Source bytes were normalized to
Git's LF representation before the complete subset; no shared Git setting changed.

[Cases.json](Cases.json) proposes radius 0.5 and 5 mm boundary controls, the written
2 mm baseline/3 mm edit, and a 2.75 mm held-out radius. Each requests the shared
baseline/edit/restore/inch/tangent-off save/reopen lifecycle. [NativeEvidence.md](NativeEvidence.md) records the exact composed-source
measurements and planned force-stop attestation. Unsupported finite-domain, orientation
and curvature-profile controls already refuse through the compiler process.

The native host file is `C:/Users/jdhar/.kit/desktop/SolidWorksTrialProgrammeHost.json`
(SHA-256 `da103cc556c82b5449908dc29dd68f4472109d7d030a059eba2178c86bc9e556`). It names registered 34.4.1 SOLIDWORKS and matching interop,
with `verification_mode: fresh_process`. Licensed binaries remain outside checkouts.
The parent owns composition onto cache candidate `45c43f58d94de87dc92ef86db62d736c2fa379d5`.
Use a fresh candidate-pinned plan/output; never resume the sealed 62-case run.
No native invocation is authorized by this record.

## External enum dependency repair

The initial source used the installed `swconst` assembly as a new compiler
reference. Existing native/cache provenance pins executable and primary interop,
so that would introduce an unbound external dependency. The current source removes
that reference and uses independently authored named API constants for fillet
feature ID 1, constant-radius type 0, circular profile 0 and default overflow 0.
All runtime interfaces still come from the already pinned primary interop.
No vendor binary, SDK code or decompiled listing is copied into the checkout.
Exact installed enum metadata confirmed values 1/0/0/0, and the repaired compiler/
selector process passed in 2.82 seconds. [EnumMetadata.json](EnumMetadata.json)
retains version 34.4.1.1011, the external metadata hash and compiled reference
roster without swconst. [EnumRepairProof.json](EnumRepairProof.json) retains exact
sources and the two failed receipt-publication attempts. The previous 80-check receipt remains historical
and is not relabeled as verification of this repair. Native evidence is bound only to the composed-source desktop protocol below.

The named API constants are traceable to these authoritative enum contracts;
the exact installed public metadata receipt separately establishes numeric values:

- [Fillet definition ID](https://help.solidworks.com/2024/english/api/swconst/SolidWorks.Interop.swconst~SolidWorks.Interop.swconst.swFeatureNameID_e.html)
- [Constant-radius fillet type](https://help.solidworks.com/2025/english/api/swconst/SolidWorks.Interop.swconst~SolidWorks.Interop.swconst.swSimpleFilletType_e.html)
- [Circular cross section](https://help.solidworks.com/2025/english/api/swconst/SolidWorks.Interop.swconst~SolidWorks.Interop.swconst.swFeatureFilletProfileType_e.html)
- [Default overflow](https://help.solidworks.com/2023/English/api/swconst/SOLIDWORKS.Interop.swconst~SOLIDWORKS.Interop.swconst.swFilletOverFlowType_e.html)

## Written seed readback

The shared seed helper uses generic dimension labels and a default native body
name. This fillet path now assigns the written `SeedBody`, `seed_width_mm`,
`seed_depth_mm` and `seed_height_mm` names without changing other recipes.
The strict verifier requires one fully defined XY rectangle, all three driving
dimensions and exact values, the blind non-thin positive-Z seed extrusion, and
the named solid body in every baseline/edit/restore/reopen observation.
[SeedContractProof.json](SeedContractProof.json) retains the full compiler/selector
pass in 2.92 seconds and the initial compiler shadowing failure. This proves the
component compiles; the composed-source native seed/name/property audit is recorded below.


## Combined prerequisite

PR #492 explicitly stacks on the current accepted source of PR #491. Combined
planner expectations preserve fillet qualification-only routing and the existing
qualification/holdout reservations. The bounded combined process proof is recorded
separately; the measured native composition is not rewritten or relabeled.

[CombinedProof.json](CombinedProof.json) records the exact 22-case integration
pass in 121.07 seconds, including qualification-only fillet routing, legacy mode
reservation/refusal, controller status propagation and the actual native interop
compiler/selector. Its setup and stale-fixture failures are retained explicitly.
No native or decoder process was launched by this combined check.
