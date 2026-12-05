# SOLIDWORKS offset-plane source ownership inspection

The accepted campaign SDK retains an owned parameter and a static plane offset for the 15→18→15 mm pilot, but its support-plane parameter link is absent. The legacy projection assumes the literal dimension name `D1`. This investigation requires the actual serialized owner chain before changing that binding.

The metadata-only source-graph probe refuses all three original archives at `moFaceRefPlnData_c`. A separate partial walk locates the selected plane root and the unresolved child. Matching-build exports, RTTI and bounded static inspection identify the source offset-display and parent-wrapper members. These facts do not complete the source graph or qualify portable plane semantics.

[The investigation packet](../../../../../../re/CadCampaign20261204/SolidWorksOffsetPlaneSemantics/README.md) contains the register, source hashes, filtered observations, tools and proposed model boundary. Original CAD, full SDK JSON, native payloads, licensed binaries and static listings remain on the PC. No CAD jobs or production edits were run for this packet. Held-out construction domains, live neutral binding, writing and native output acceptance remain open.
