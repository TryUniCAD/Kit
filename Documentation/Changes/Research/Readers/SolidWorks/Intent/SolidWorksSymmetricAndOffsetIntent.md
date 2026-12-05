# SOLIDWORKS symmetric and offset extrusion intent

The native part reader now preserves a midplane extrusion as `mid_plane` with `symmetric = true`. Its analytic fallback bounds use half the stored full depth on each side of the sketch. A rectangle with a dimensioned offset start retains that signed start in `ExtrusionFeature.offset`; the sign follows the saved start-direction flag independently of the extrusion reverse flag.

The existing closed rectangle cursor accepts end code 6 and the exercised offset-start record. The persisted start code is 5, which the vendor loader normalizes to API start code 3. The offset has its own display dimension and parameter. The reader binds the forward length and start offset to their respective actual display owners. It no longer chooses the offset as the forward depth when native dimension enumeration changes after a save. The existing terminal base-boss proof supplies `create`; operation code zero alone does not establish that result.

The top principal datum is included when its complete saved frame, origin, normal, handedness and datum identity agree. Contradictory owned references still fail. The new extent route uses the existing bounded display-cache check: the actual parameter and second cache copy agree exactly, while the first derived copy may differ by at most two ULPs.

## Verification

The campaign compared 120 independently authored, saved and reopened native inputs: 80 offset-start archives and 40 midplane archives. These include unchanged saves, driving edits, inch display, principal-plane changes and reverse-direction contrasts. All preserve the native forward depth, signed offset, symmetry, reverse flag and first-body operation. The broader deterministic comparison covers all 268 admitted archives and retains unresolved native records and conversion acceptance separately.

The existing public archive compatibility checks and the contradictory principal-axis check run through the repository's normal integration suite. Raw campaign archives remain private because their bookkeeping streams include user and home-path strings. No archive bytes were patched or published to work around that restriction. [Research procedure and evidence](../../../../../../re/CadCampaign20261204/SolidWorksSemantics/README.md).

## Limits

This change preserves measured intent. It does not qualify a complete feature, a writer, a conversion route or native acceptance of Kit output. Thin walls, two-direction extrusion, other start branches, retained native records and same-family held-out qualification remain open. No vendor data is added to production, and no CAD process runs in the reader.
