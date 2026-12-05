# Unwind entries can split a serializer

A PE runtime-function unwind interval was initially treated as the end of one logical serializer. In the installed SOLIDWORKS binary, ThinSpec's serializer starts at RVA `0x9e1f70`; its first unwind interval ends at `0x9e202d`. The load branch targets `0x9e2028` and continues past that boundary. Stopping at the interval end hid the load path and falsely suggested a store/load difference.

Follow the bounded direct branch graph, record instruction/branch limits, stop known nonreturning paths and report unresolved destinations. Keep the exact binary hash with every RVA. An unwind boundary alone cannot prove a semantic routine is complete.

[The matching-build grammar](../../../../../re/CadCampaign20261204/SolidWorksThinSemantics/Loader/FieldGrammar.md) records the corrected 202-instruction traversal and private-listing hash. No vendor listing is published, and no store/load asymmetry is claimed.
