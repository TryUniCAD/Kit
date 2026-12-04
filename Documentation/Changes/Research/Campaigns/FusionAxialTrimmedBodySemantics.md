# Decode native axial trim topology and geometric measures

The campaign's [axial research decoder](../../../../re/CadCampaign20261204/FusionCurvedSemantics/README.md) now reads the actual current journal body for seven hole and pattern archives. It retains complete circular inner loops, periodic edges, planar caps and cylinder surfaces. Reciprocal ownership and a complete topology census remain required.

Volume, centre and area derive from the decoded surfaces and trim geometry. The calculation does not use native mass-cache values or captured authoring calls. All seven files match independent native body count, volume, area, centre, bounds and vertex/edge/face counts. Both semantic repeat reads agree. Real command processes reject altered surface-area evidence and altered CAD input hashes without publishing output; [the receipt](../../../../re/CadCampaign20261204/FusionCurvedSemantics/Evidence/ProcessChecks.json) records those checks.

Run with Python 3.14 and an unused external output directory:

```sh
.venv/bin/python re/CadCampaign20261204/FusionCurvedSemantics/DecodeAxial.py --output /tmp/KitFusionAxialNew
```

The scope is a single unplaced solid with full Z-axis circular cylinders and axial planar caps. Unsupported trims, surfaces and placements refuse. The research reader retains periodic vertex-owner code `2` as unqualified knowledge. Production planar parsing is unchanged. Complete feature semantics, snapshot consistency, same-family holdouts and native conversion acceptance remain unfinished.
