# Active circles on face sketches

The SOLIDWORKS reader keeps the saved modeling role for an ordinary closed
circle in the five-marker face sketch layout. The center and rim precede
two support records and a closure that points to the same rim endpoint
twice. The closure must identify an active circle and reference its center.
An explicit construction role or different layout retains the previous
behavior. The reader does not infer a new closed profile or support frame.

Open a saved part with the strict SDK or `kit decode`. Inspect the circle
entity's `construction` field. [The retained part](../../../../../../re/solidworks/CatalogueEvidence/FaceProfile/UpToPlane.SLDPRT)
comes from checkpoint
`1771644d1bad61ab5113029c8b18c766bfee884fb4d48186539e1ad31b244a2f`.

The previous reader marked all 364 circles as construction geometry.
The corrected reader matched the independent native role and radius across
364 distinct Run04 archives from 52 checkpoints. A public SDK control
changed the closure role to construction and confirmed it stayed construction.
Only 83 archives had a bound diameter constraint on the measured circle.
Missing bindings, support identity and native acceptance remain open.

Stephen316 / Codex owns A08c-FaceCircleRole on `codex/bound-circle-role`.
Item `PVTI_lADOFJcHKs4BtfoKzhMcXwE` remains In Progress. This work depends on
the retained native sketch observations. Its bounded exit requires agreement
on the saved role without changing the original radius or reference binding.
