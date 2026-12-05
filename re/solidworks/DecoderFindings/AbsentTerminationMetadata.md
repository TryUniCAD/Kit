# Absent termination metadata

Confidence: confirmed projection defect; no new native format rule is claimed.

Hash-verified public decode cache entries from the four preserved chamfer cases contain sixteen `native:None` values at RecipeFeature attributes/end_condition.
Their termination_code is null. The correctly typed SeedFeature extrusion end is blind.
Core/Adapter.OperationAttrs calls ReadEndMode for every operation with length_mm, including chamfer distance. ReadEndMode(None) makes the string native:None.
This string is a Python absence marker, not a stored native enum value. ReaderEvidence then classifies that invented string as uninterpreted native code.
The active PR476 LengthAttrs module repeats this applicability error. No source changes have been applied there.

The bounded repair retains absent raw termination_code and all existing metadata, and omits only an inapplicable end_condition for nonextrusions with no code.
Required extrusion absence and every actual unknown code must remain unresolved.
Real retained-archive before-after and independent feature-family controls are required before the repair is proven.
No native oracle or new vendor field inference is authorized in this task.
