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
configured approval. No native capture has run, and no portable CAD or production
acceptance is claimed. Original 62, fillet427 and chamfer0309 evidence is immutable.

[CompilerSelectorProof.json](CompilerSelectorProof.json) records the real installed-interop compiler/selector pass in 3.56 seconds. [IntegrationProof.json](IntegrationProof.json) records 112 passing process checks in 149.74 seconds, including blind/through-all compiler guards, invalid-input refusals, registry/planner/controller compatibility and previous fillet/chamfer compiler/selector boundaries. Missing scratch-parent setup and duplicate-basename collection failures are retained; only new filenames were repaired. No CAD or decoder ran. Actual native profile ownership/center constraints, hole identity, diameter edit/restore and fresh-owner saved-part readback remain pending.
