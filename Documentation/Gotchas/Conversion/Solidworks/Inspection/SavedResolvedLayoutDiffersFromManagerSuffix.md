# Saved resolved layout and manager suffix can differ

The manager suffix word in `Contents/CMgr` controls the optional body-mapping
record at the end of `Contents/Config-0-ResolvedFeatures`. A native save of an
ordinary planar polygon boss uses the saved feature-record layouts even when
that word is zero. Its resolved feature graph ends immediately after the roots.
Its active partition also has no `BODY_MATCH` attribute.

Select the saved feature layout independently of the manager suffix. In the
saved blind-prism lane, require the matching owned `ATOM_ID_2001` and
`LAST_BODY_MODIFYING_FEATURE_ID` attributes and the complete prism boundary
check before binding a partition. If `BODY_MATCH` exists, verify it against the
archive match words. [Saved partition atom IDs can repeat](../Geometry/SavedPartitionAtomIdsCanRepeat.md)
describes why identity fields alone are insufficient.

The same save can expose an empty Sheet-Metal Master row in keywords. The
configuration owns a direct `moSheetMetalMaster_c` record with a zero body
count. Retain its configuration provenance and distinguish it from resolved
sheet-metal features. [Direct owner and populated master refusal](../../../../../re/solidworks/measurements/2026/OrdinaryPartConfigGraphReview01.json)

[Saved polygon evidence](../../../../../re/solidworks/measurements/2026/AutomationSemantics/SavedPolygonBinding.json)
