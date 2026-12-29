# Resolve canonical assembly component names

The assembly reader compares case-folded NFC path segments while preserving
the exact spelling of the selected source. Equal best suffix scores remain
unresolved. Pinned sibling staging rejects canonical duplicates. Assembly
JSON uses compact separators and must still reconstruct byte-for-byte under
the existing 256 MiB document limit. Part serialization is unchanged.

Run the dependency inventory from the clean pinned checkout with the
research Python environment and an unused report path.

```sh
python -B re/automation/Acceptance/CanonicalComponents/Inventory.py NEW_REPORT
```

The [paired supervisor results](../../../../../re/automation/Acceptance/CanonicalComponents/Evidence.json)
preserved all 58 standalone part documents and all 65 previously matched
links. The new reader matched 92 links against 57 parts. The largest
assembly linked 61 documents with 772 mates in 262,156,380 bytes.
The inventory found 42 canonically equivalent references. Fifteen belong
to the held V8 and are excluded from the 27 additional verified links.
Equal-score and longer-suffix probes passed on four affected assemblies.

Eight references lack sources across the six inputs. Missing nested turbo
mates still prevent publication of one assembly. These are research reads
without native conversion acceptance.
