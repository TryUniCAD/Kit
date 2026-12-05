# Reserved catalogue recipe modes

Catalogue authoring plans distinguish recipes reserved for another capture mode from unavailable native builders.
The new `authoring_mode_unselected` status includes `available_capture_modes`.
The existing mode and application guards supply that list.
No automatic mode switch or native dispatch is added.
Explicit case filters retain `not_selected`, and unavailable builders retain `authoring_recipe_unavailable`.
Reserved entries still prevent complete catalogue coverage.

The fixed discovery cohort contained 575 unavailable-labelled entries.
Source-bound classification identified 325 outside written recipe scope, 243 without native builders, and seven reserved entries using six existing recipe families.
Those six families are existing implementations, not new support delivered here.
The [research record](../../../../../../re/automation/Acceptance/CatalogueSemanticClusters/README.md) retains exact receipt counts, prerequisites and limits.

## Verification

The candidate plan-only process exited zero in 20.7786932 seconds.
All 62 sample IDs and canonical case payloads matched the original discovery plan.
Preparation reported 10 planned entries, 568 unavailable and seven reserved entries.
No Store, decoder execution or native application was started.
The preceding sparse-import failure remains retained separately.
The existing planner and controller process tests cover mode selection, refusal and result propagation.
All 16 checks passed in 118.33 seconds. Current-head CI and configured review remain pending.

All 62 native captures and 570 archive decodes remain semantically unresolved.
Native acceptance, new builders and portable conversion are outside this reporting repair.

Integration repair preserves the research runtime and original unresolved counts
while rebuilding planning views against current main. Current-head CI, configured
review and native queue acceptance remain pending; no new native run is claimed.
