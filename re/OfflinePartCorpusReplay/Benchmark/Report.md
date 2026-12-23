# Ten-input offline decoding benchmark

All ten inputs produced document.json and receipt.json through strict readers.
No CAD application, API or SSH connection was used.

End-to-end CLI wall time: **9.823 seconds**.
The five-file format batches ran concurrently.
This includes source integrity checks, decoding, typed JSON reconstruction and output publication.
Installation, earlier preparation and later independent audit are outside this timed run.

| Batch | Files decoded | CLI wall time |
| --- | ---: | ---: |
| solidworks | 5 | 5.635 s |
| fusion | 5 | 9.781 s |

## Itemised phases

These timings come from a separate instrumented replay, with different cache conditions.
They are not a decomposition of the earlier CLI wall time.
Both replays produced byte-identical decoded documents.

| Phase | SOLIDWORKS | Fusion |
| --- | ---: | ---: |
| reader module import | 0.038 s | 0.037 s |
| manifest and tree | 0.186 s | 0.185 s |
| sdk integrity hashing | 1.209 s | 1.188 s |
| read and check git blobs | 0.025 s | 0.018 s |
| sdk import | 1.258 s | 0.000 s |
| read parse validate serialize reconstruct | 0.792 s | 0.000 s |
| read and parse including first import | 0.000 s | 2.589 s |
| validate serialize reconstruct | 0.000 s | 2.667 s |
| receipt evidence and fingerprint | 0.077 s | 1.070 s |
| durable output writes | 0.012 s | 0.147 s |
| other bookkeeping and publication | 0.045 s | 0.088 s |

## Each input

Per-file timings below include the reader and evidence/output work inside each instrumented file operation.
The first Fusion input includes initial SDK import.
Shared manifest, source hashing and process startup are excluded from these per-file values.

| Format | Input | Timeline entries | Sketches | Parameters | Bodies | Unresolved | Profiled file time |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| solidworks | PINZA DE COMPRESOR.SLDPRT | 26 | 1 | 8 | 1 | 108 | 0.216 s |
| solidworks | COJINETE INFERIOR.SLDPRT | 26 | 1 | 3 | 1 | 83 | 0.233 s |
| solidworks | COJINETE SUPERIOR.SLDPRT | 29 | 2 | 5 | 1 | 74 | 0.106 s |
| solidworks | SEGUIDOR DE LEVA.SLDPRT | 27 | 2 | 3 | 1 | 77 | 0.106 s |
| solidworks | ABRAZADERA DE CUBIERTA DE TURBINA.SLDPRT | 31 | 2 | 9 | 1 | 142 | 0.221 s |
| fusion | depth07_a.f3d | 2 | 1 | 2 | 1 | 1 | 2.834 s |
| fusion | depth07_b.f3d | 2 | 1 | 2 | 1 | 1 | 0.857 s |
| fusion | depth07_return.f3d | 2 | 1 | 2 | 1 | 1 | 0.936 s |
| fusion | depth13.f3d | 2 | 1 | 2 | 1 | 1 | 0.895 s |
| fusion | depth29.f3d | 2 | 1 | 2 | 1 | 1 | 1.013 s |

## Verification and limits

Independent audits verified all ten input pins, receipt fingerprints, neutral hashes and typed reconstruction results.
The decoded documents contain 149 timeline entries, 13 sketches, 38 parameters and 10 bodies.
These are document inventory counts, not counts of newly reverse-engineered or fully qualified feature families.
The receipts retain 489 unresolved findings: 484 SOLIDWORKS findings and five unavailable native-evidence findings in Fusion.
Full semantic qualification and native acceptance remain unverified.
The initial unsupported-sketch trial is preserved separately at /private/tmp/KitDecodeTen20261203.

The full ten-file CLI workflow exceeded a three-second target.
The separate replay spent substantial time hashing 4,734 SDK files and reconstructing/verifying JSON.
No performance threshold, acceptance rule or reader fallback was changed.
