# Grouped fresh reopens need distinct document names

Every editing worker saves its first driving edit as `edit-0.SLDPRT`. Putting several such files in a single verifier requires a distinct local filename for every case and edit. Stage each saved byte sequence under a case-specific basename, check the hash and the document path returned by SOLIDWORKS, and keep every reopened document through the batch measurements. A before/after hash and the original editor's exit record tie the fresh observation to the saved file.

The [desktop batch command](../../../../../Changes/Research/Encoder/SolidworksDesktopReaderWriterBatch.md) preserves the actual document count before termination and the exit evidence for the owned instance.
