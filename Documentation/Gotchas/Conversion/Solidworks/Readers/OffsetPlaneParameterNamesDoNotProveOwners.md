# An offset parameter name does not prove its plane owner

## Expectation

A reference-plane offset control should remain linked to its support plane when the native dimension has an authored name.

## Observed behavior

The campaign pilot names the actual offset control `offset_mm`. The legacy `Planes` projection constructs only a `D1` parameter identity. A/E/B reads retain a driving parameter and static offset values of 15, 18 and 15 mm, and their current frames match native readback, but all three support-plane offset links are null.

Replacing `D1` with the observed name would still rely on a label. The strict source graph instead stops at `moFaceRefPlnData_c`. The partial selected plane has an empty ordinary parent concept list; neither a previous-feature dependency nor matching geometry establishes its actual construction reference.

## Required proof

Read the complete source graph and follow the selected plane-data record to its actual local reference wrapper and loader-named offset slot. Resolve the display, handle, dimension, live parameter and part aliases. Derive and verify the current frame only after that ownership is established. Preserve unsupported constructions explicitly.

A future dedicated bound definition also needs explicit writer accounting. The direct FreeCAD writer currently excludes native reference-plane records before inspecting their definition. The model stage must prove that a bound offset is required and refused by unsupported writers, including after source qualification markers are removed.

[The source-ownership inspection](../../../../Changes/Research/Readers/SolidWorks/Intent/SolidWorksOffsetPlaneOwnershipInspection.md) records the current evidence and limitations. No production binding repair or native output qualification is claimed.
