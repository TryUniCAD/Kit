# SOLIDWORKS mixed annular batch can stop before verification

The pinned P05 legacy catalogue generated a 360° baseline on
each of three owned attempts. The 135° case then failed in the
initial builder with a geometry selection exception. The stack
stopped at the builder and did not identify which selector failed.
The failed batch left both cases without controller-accepted
native evidence, even though the full-ring baseline files existed.

Retain the managed attempt receipts and the unaccepted files
under their original pins. To progress an unaffected case, prepare
and run a separately sealed single-case intake. Its eventual
results apply to that case.

[Measured native refusal and baseline archive hashes](../../../../Changes/Research/Workers/SolidWorks/Verification/SolidWorksAnnularCatalogueAuthoringRefusal.md)
