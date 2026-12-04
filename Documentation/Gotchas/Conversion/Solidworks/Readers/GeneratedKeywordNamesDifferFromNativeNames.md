# Generated keyword labels differ from native names

## Expectation

A reader timeline name can appear to be a name stored in the source document.

## Observed behavior

The SOLIDWORKS reader generates a type-and-id label when both keyword and resolved-record names are empty.
An accepted source contains keyword object 19 with `Name=""` and `Type="Exploded Views"`.
The reader labels this object `Exploded Views 19`.
The bound native traversal contains no node with that name.

This discrepancy does not establish that the capture missed a feature or that the reader should discard the object.
The reader preserves the original keyword attributes under `FeatureStep.attributes.native_properties`.

## Workaround and limits

Inspect the retained keyword attributes before treating a timeline label as a stored source name.
Keep name-presence discrepancies unresolved until the relevant native inventories are measured.
Preserve the keyword object and its empty source name.
Do not treat matching display names as complete feature inventory evidence.

The [bound finding](../../../../../re/solidworks/CatalogueEvidence/GeneratedKeywordName.md) records source hashes, measurements, and the remaining native check.
