# Empty offset caches need an explicit cardinality check

A selected face cache list must contain exactly one cache in the supported offset profile. A framed source with an empty list passed record parsing, then indexing its first element raised `IndexError` through the public SDK. This bypassed the controlled semantic refusal contract.

The strict checker now unpacks exactly one cache. Missing and multiple caches raise `ValueError` before the cache fields are used. Real archive mutations cover both cases through the public SDK; the original baseline still decodes. This does not qualify additional cache or offset variants.
