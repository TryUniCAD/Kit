# Read a property manager without a cut list

The SOLIDWORKS reader recognizes the saved version-19000 property manager with one key-zero container, an empty schema-one file-property owner and an explicitly null cut-list owner. This is the owner graph in the P02 sketch-only controls. File and configuration XML still go through their normal literal grammar and saved ownership checks. Save provenance and the empty configuration owner are preserved.

The manager, file owner and container must parse completely. Nonzero flags, unexpected owners, populated lists and trailing bytes still cause the property diagnostic. The version-18000 guard keeps its existing concrete cut-list requirement.

Use ordinary strict SDK open or `kit decode`. The process regression verifies the five receipt-pinned P02 archives across repeat saves, a diameter edit, inch display and YZ sketch support. Three in-memory manager variants verify rejection of an unexpected file owner, a nonzero policy flag and trailing data while preserving the inspected model.

Two other P02 cases from sealed Run32 and Run35 checkpoints reproduce the issue across ten additional reopened archives. All ten get the qualified empty property result. Comparison with the parent revision preserves all non-property fields on those ten files and eight independent P03 rectangle archives. These are bounded property results. General decoder and conversion qualification remain open.

[Evidence and reproduction](../../../../../re/solidworks/PropertyResearch/SketchOnlyPropertyOwners.md)
