# Fusion ACT tail capacity audit

`CadCampaignFusionActTail` adds a deterministic research audit for 39 explicitly pinned existing archives and 14 recorded source-related comparisons. It checks all ACT frame/member cursors, metadata owners, surrounding index offsets, exact typed-prefix re-emission and complete segment reconstruction. It publishes only tail lengths, hashes and equality predicates.

Use [the audit procedure](../../../../../re/CadCampaign20261204/FusionActTail/README.md) with the accepted frozen authored reader snapshot, accepted pins and an unused external output. Four CLI process checks verify a pinned repeat and refusal of changed source pins, recorded facts and actual input bytes.

All 367 ACT records closed at their typed boundaries; all 39 ACT streams and metadata reconstructed exactly. The corpus retains 118 uninterpreted tail bytes. The cumulative name-length formula matches all 14 pairs with every non-name field/frame/header width checked, while direct prior-suffix byte equality fails 11 of 13 nonempty comparisons. The simpler name-only formula has two recorded counterexamples.

This establishes layout correlation and disproves prior-suffix replay for the main edit corpus. It does not establish a tail semantic owner, allocation rule or ignored-byte domain. [The specific gotcha](../../../../Gotchas/Conversion/Fusion/Records/ActComponentNameLengthChangesRetainedExtent.md) explains the distinction.

A root-only native contrast plan and independently authored, offline-parsed script are prepared but unexecuted by this child. No production path, strict Move guard, writer support or qualification flag changes. Fully decoded and conversion-accepted features remain zero. Exact evidence is bound by [the retained receipt](../../../../../re/CadCampaign20261204/FusionActTail/Evidence/Receipt.json).
