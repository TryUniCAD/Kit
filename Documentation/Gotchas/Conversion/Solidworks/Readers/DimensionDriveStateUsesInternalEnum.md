# Dimension drive state uses an internal enum

The saved dimension state must not be interpreted with the public API enum values. In the matching SOLIDWORKS binary, `Dimension_c::setDriving` writes 16-bit member `f68=0`; `setDriven` writes `f68=1`. The named getter reads the same member. The public API documents driving as 2 and unknown as 0.

All 40 thin archives retain internal zero for D1, D5 and D6. The native API independently reports D1/D5 as driving state 2. D6 is absent from that enumeration, but its same concrete dimension class and named setter semantics establish its internal driving state. This does not establish D6's activity in the selected wall mode or independent edit qualification.

A preliminary zero-to-zero comparison suggested an unknown role and a load-time state change. Matching setter constants refute that comparison; no load/fixup phase change was proved. Translate semantic states from the exact loader methods, retain both raw domains and do not infer an active control from its role.

[The role evidence](../../../../../re/CadCampaign20261204/SolidWorksThinSemantics/Loader/ThinIntent/Evidence/RoleMeaning.json) records the exact binary hash, method RVAs, source spans and the correction. No vendor listing is published.
