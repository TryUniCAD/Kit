# A JSON writer can be the first configuration reader

The [earlier cache](../../ColdPublicationLayout.md) helped when the same interpreter read the original part before writing. A fresh interpreter can start with only the JSON projection and measurement. Rebuilding the source inside `RestorePart` is then its first configuration decode. Reading a file there violates the writer boundary even when the file contains only a grammar. Reading it at import also breaks the plain writer startup guard.

Construct [fresh layout scopes](../../../../../../src/convert/adapters/solidworks/Config/RootLayout.py) from the registered rules in memory. Keep the reference JSON in the parent and run each publication in a separate interpreter. Check both the reconstructed output and the worker input audit.

The old research worker also passed a measurement to a JSON export that it expected to refuse. [Measured document writes](../../../../../Changes/Solidworks/Construction/MeasuredDocumentWrites.md) deliberately support that export. Check refusal without the measurement, then keep a separate measured export into a clean stream and require the editable projection to contain no archive fields.

[Process coverage and offline evidence](../../../../../Changes/Solidworks/Construction/MeasuredJsonProcess.md)
