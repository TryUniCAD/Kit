# A design-only SOLIDWORKS read does not request mass

The campaign semantic comparison requested `include_brep=False`, then compared native body volume with the omitted geometric measure. All 120 midplane and offset-start inputs therefore recorded a missing volume. That result described the selected read options, not the full decoder's geometric support.

With `include_brep=True`, the existing public reader returns a validated planar Brep, volume, centre and bounds for all 120 inputs. A separate reconstruction from the decoded typed profile, live depth, signed start offset, symmetry and support frame matches the native measurements and every directed partition face ring. No production body-code change was needed.

Record unrequested geometry as `not_requested`. To verify mass, request full geometry explicitly and validate its design-body ownership before reading `body.topology.volume`, `body.attributes["solidworks.body_centroid_mm"]` and `body.topology.bounding_box`. Preserve design-only results and all remaining native-record and acceptance gaps. A correct body measure does not establish a complete decoder or accepted writer.

[The full geometry report and procedure](../../../../../re/CadCampaign20261204/SolidWorksBossGeometry/README.md) records accepted source `de83a5cbcc75cc50dd616277f75a8352d0ae7c5b`, 1,200 comparisons and zero mismatches without running a CAD application.
