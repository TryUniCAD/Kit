# Class references need the map counter

## Expectation

A SOLIDWORKS feature record whose class name is missing looks unidentifiable once the typed reader stops earlier in the stream.

## Actual behavior

A later record of a class carries a two-byte reference, `0x8000 | index`, instead of the class name.
Classes and objects share one counter, so the definition tag of a class takes the counter value at that moment.
The index is therefore known even when the reader cannot read the body that follows the tag.

The first four bytes of `Contents/Config-0-ResolvedFeatures` hold the starting counter.
It is valid even when the reader cannot finish `Contents/Config-0`, which supplies the inherited entries.

## Workaround

Walk the typed roots until the first unsupported body and keep the indices read before it, plus the index of the stopped root.
Resolve a reference only against those indices, and only when the definition precedes the record.
Leave every other reference unresolved. `RecordClasses.py` follows this rule.

[Offline decision worker](../../../../Changes/Research/Working/Offline/OfflineDecisionWorker.md)
