# Feature inventory reuse does not reach catalogue workers

The resident reader initially served `FeatureDecodeSession.py` only.
`kit run solidworks` dispatches `InferenceGrid/RunFeatureCatalogue.py` instead.
Its supervisor creates separate inference and native-capture decode workers.
Merging a resident feature-inventory reader therefore did not keep the catalogue SDK alive.

The catalogue now owns a reader for its supervisor lifetime and routes scheduled SOLIDWORKS decode jobs through a private mailbox.
Check `SolidworksReaderSession.json` and the controller results for the same reader PID and one initialization.
See [the catalogue integration](../../../Changes/Research/Readers/Sessions/SolidworksCatalogueResident.md).
