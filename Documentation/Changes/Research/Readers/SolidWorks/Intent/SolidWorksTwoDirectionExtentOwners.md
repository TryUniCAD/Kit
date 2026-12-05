# SOLIDWORKS two-direction extrusion owners

The part reader now preserves both independently driving depths of the measured rectangular two-direction extrusion. The forward and secondary lengths follow the two actual native display owners. Both end conditions remain blind. The primary reverse flag controls the forward side, and the secondary length extends on the opposite side. The body bounds include both caps.

The complete native rectangle cursor accepts the exercised combination of single-end word zero, two blind end codes, sketch-plane start and cap occurrence order `(1, 0)`. It cross-checks those fields before accepting the feature. Ordinary single-ended parts retain cap order `(0, 1)` and their existing caller defaults. Native file, feature, clock, cap alias, parameter identity, map and whole-stream closure checks remain active. Unknown combinations do not obtain this ownership proof.

The existing first-body proof now completes for this end record and supplies the neutral `create` operation. It does not interpret operation code zero as a universal body-creation flag.

## Verification

The research verification reads all 30 admitted native archives from three independently authored discovery cases. These include unchanged saves, four driving edits per case, inch display, principal-plane changes and reversed direction. All 60 raw binary64 length values match the independently reopened API's SI values exactly. The 6.825 mm secondary edit remains 6.825 mm instead of the rounded keyword value 6.83 mm.

Full SDK geometry and a separate prism built from the decoded rectangle, frame and both lengths match native volume, centroid and bounds. Every directed face ring of the independently built prism matches the decoded native partition. The two sets provide 180 geometric measurement comparisons with zero mismatches.

Three new public real-archive integration cases change cap occurrences or the single-end word and verify that contradictory combinations lose the complete terminal-boss proof. They run in the existing repository test discovery and merge-queue suite. Existing public native archive compatibility checks also pass. Raw campaign archives stay private because their bookkeeping streams include user and home-path strings. [Procedure and evidence](../../../../../../re/CadCampaign20261204/SolidWorksBidirectionalSemantics/README.md).

## Limits

This result preserves measured intent and source geometry. It does not complete the feature, a writer, conversion acceptance or the parent campaign. Same-family held-out qualification, other end/start combinations, thin walls and native-only retained records remain open. No vendor data is added to production, and no CAD application runs in the reader or verifier.
