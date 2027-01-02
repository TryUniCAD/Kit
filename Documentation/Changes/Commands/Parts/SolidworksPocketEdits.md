# Edit and preview generated blind pockets

## Usage

Start from an archive supported by the [generated pocket reader](../../Solidworks/Inspection/Parts/Curves/GeneratedPocketSolids.md).
The SDK accepts a full read, a design-only read or the editable JSON returned from an earlier edit.
Use parameter IDs, since the stock, optional circle size and pocket can all display D1.

```python
from convert import open_document
from convert.api.EditPartSizes import EditPartSizes
from convert.api.PreviewPart import PreviewPart
from interchange.document.Models.DocumentModel import CadDocument

part = open_document("SdkPocketA.SLDPRT", include_brep=False)
stock, radius, depth = part.parameters
edited = EditPartSizes(part, {stock.id: 20.5, radius.id: 6.3, depth.id: 6.8})
loaded = CadDocument.from_json(edited.to_json())
preview = PreviewPart(loaded)
volume = preview.Bodies[0].topology.volume
original = EditPartSizes(loaded, loaded.metadata["solidworks.original_sizes"])
```

All edited lengths are in millimetres. The middle parameter drives a radius or diameter according to its sketch relation.
A free circle has no middle parameter. The [circle size belongs to the sketch](../../../Gotchas/Conversion/Solidworks/Readers/StockBodies/PocketDriverOwners.md) in the editable projection.
Change lengths together if the new pocket would run past the previous stock. The final profile must leave a floor and walls.

The editable JSON retains the source identity, original file locator, save time, driver set and original lengths in metres.
The projection excludes the source archive and derived solid.
Before editing or previewing it, Kit rebuilds the original part from these values, matches its digest, reads the new archive and compares both the baseline and the current design.
An unrelated change to a sketch, feature owner or source geometry fails the comparison.
The preview returns geometry separately. Saving edited JSON and saving a native part have separate acceptance requirements.

## Evidence

The [Windows edit report](../../../../re/solidworks/measurements/2026/GeneratedPocketEdits01.json) records revision `0789e37ec509888a02aedfbd213fe8e5febd2731`.
The six original classic and quick archives at `d7d403652906601d466349571b20e3cfb14ff4ce` each supplied a full and a design-only read.
The radius and diameter designs each had four edits per read. The free circle had three.
All 44 edits changed exactly the requested values, survived JSON loading and returned the original JSON digest on undo.
The two read modes produced identical edited and preview document digests for every matching input.
Each preview retained one shell with eight faces, fourteen edges and ten vertices.

Independent calculations from the stock and removed cylinder gave maximum absolute differences below 4 × 10⁻¹² mm³ for volume and 2 × 10⁻¹⁵ mm for centroid components. Surface areas agreed exactly in this comparison.

The [default compression report](../../../../re/solidworks/measurements/2026/GeneratedPocketCombined01.json) at `df1625189037ec05d2fa717ac3343b654baf2f7d` records three further edits to 25.25 mm stock and 22.125 mm pocket depth. The two driven designs also used a 4.625 mm radius or 9.25 mm diameter.
All three restored the baseline JSON exactly. On this Windows installation default compression matched the quick archives, so this evidence does not exercise a distinct third byte encoding.
[Shared integration cases](../../../../tests/Convert/Solidworks/PocketEdits/) cover both read modes, restoration, geometry, invalid inputs and the publication boundary.

## Limits

Only these independent lengths are editable. Support changes, moved centres, additional bodies, through cuts and vendor-authored archives are outside this route.
An original compressed using the host library requires a matching compressor if neither portable mode reproduces the archive.
This evidence covers offline previews. It grants no native publication or general cut qualification.
