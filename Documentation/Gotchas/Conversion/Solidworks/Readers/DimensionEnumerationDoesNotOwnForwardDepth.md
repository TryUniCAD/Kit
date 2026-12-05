# Dimension enumeration does not own forward depth

## Expectation

The first length dimension returned for an extrusion was treated as its forward depth.

## Actual behavior

In the campaign's offset-start saves, the feature has separate `D1` forward-depth and `D19` start-offset dimensions. After an unchanged save or a driving edit, the legacy reader could choose `D19` first. A model with native depth 10 mm and offset 5 mm then appeared to have depth 5 mm. An offset edit to 8 mm made the mistaken depth appear to change to 8 mm.

The independently reopened API reports retain both values. The native end record points to the forward display; its start record points to the offset display. Their length parameters and names resolve independently in the complete closed archive cursor.

## Required handling

Bind each dimension through its actual display owner. Preserve all unrelated dimensions. The raw start code 5 normalizes to the API's offset start code 3. Apply the saved start-direction flag to the offset independently of the extrusion's reverse flag. Do not repair this with name-order assumptions, sample-specific offsets or a lookup table.

[Campaign findings](../../../../../re/CadCampaign20261204/SolidWorksSemantics/README.md) · [Reader change](../../../../Changes/Research/Readers/SolidWorks/Intent/SolidWorksSymmetricAndOffsetIntent.md)
