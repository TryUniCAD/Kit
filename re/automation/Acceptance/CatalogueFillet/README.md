# Bounded constant-radius fillet authoring

Task `A08c-FilletConstant` is active, owned by Codex on
`codex/catalogue-fillet-builder`, based on `734bdc6c3236733cab1feb4538a53979e1f9902f`.
Delivery is its own normal PR, separate from reserved-mode classification.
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
cross-section extent. Native legality and readback remain unverified until measured.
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
No oracle window has been granted. No native evidence, decoder resolution,
portable qualification, or production conversion acceptance is claimed.
Original captures and the existing 62-case cohort remain immutable.

## Process evidence and proposed native roster

The full-source native interop compiler and source-independent selector boundary
passed without starting an application. The complete bounded compiler/registry/
planner/edit/variant/refusal subset then passed 80 checks in 121.77 seconds.
[ProcessProof.json](ProcessProof.json) retains exact source hashes, commands and
the initial missing basetemp-parent setup error. Source bytes were normalized to
Git's LF representation before the complete subset; no shared Git setting changed.

[Cases.json](Cases.json) proposes radius 0.5 and 5 mm boundary controls, the written
2 mm baseline/3 mm edit, and a 2.75 mm held-out radius. Each requests the shared
baseline/edit/restore/inch/tangent-off save/reopen lifecycle. These are proposed
measurements, not passing native evidence. Unsupported finite-domain, orientation
and curvature-profile controls already refuse through the compiler process.

The native host file is `C:/Users/jdhar/.kit/desktop/SolidWorksTrialProgrammeHost.json`
(SHA-256 `da103cc556c82b5449908dc29dd68f4472109d7d030a059eba2178c86bc9e556`). It names registered 34.4.1 SOLIDWORKS and matching interop,
with `verification_mode: fresh_process`. Licensed binaries remain outside checkouts.
The parent owns composition onto cache candidate `45c43f58d94de87dc92ef86db62d736c2fa379d5`.
Use a fresh candidate-pinned plan/output; never resume the sealed 62-case run.
No native invocation is authorized by this record.
