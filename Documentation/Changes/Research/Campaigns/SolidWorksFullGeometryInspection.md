# SOLIDWORKS full geometry inspection

The campaign now separately verifies full public geometry for 120 native midplane and offset-start archives. The prior semantic report deliberately disabled Brep reading; its missing volume is classified as geometry not requested. The historical report remains intact.

The existing reader already supplies valid planar bodies. No production body code changed. Four offline workers repeat each full public read, validate actual body ownership, independently build a prism from decoded typed profile and extent intent, integrate its volume and centre, and match every directed face ring against the decoded partition. Both routes match independent native measurements across all 120 files: 1,200 comparisons passed with zero mismatches.

Run `re/CadCampaign20261204/SolidWorksBossGeometry/VerifyGeometry.py` with the accepted source-only checkout, retained native evidence, a new external output path and `--workers 4`. [The procedure](../../../../re/CadCampaign20261204/SolidWorksBossGeometry/README.md) documents exact arguments, input custody, source pins, physical checks and limitations. [The read-option gotcha](../../../Gotchas/Research/Workers/Verification/DesignOnlySolidWorksReadDoesNotRequestMass.md) prevents unrequested geometry from being reported as unavailable decoding.

No new native session ran, no private CAD file was published, and no completion flag was promoted. Discovery variants do not establish same-family heldouts. Native-only records, retained source bytes, source inventory and emitted-file acceptance remain unfinished.
