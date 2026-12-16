# Null cut-list owner in P02

The SOLIDWORKS 2026 archive manager and container serializers are documented against the saved build and model-module digest in [SOLIDWORKS part sidecars](../../../Documentation/Changes/Research/Writers/SolidWorks/Metadata/SolidWorksPartSidecars.md). The container stores three archive objects in the order file, cut list and weldment. The archive object decoder resolves an explicit null marker before opening a child body.

The original P02 save and its four native reopened variants have a complete 102-byte manager. The manager root contains the advanced architecture word, one key-zero container and zero final policy. The concrete file owner has two null list pointers. The next pointer is null. The final weldment pointer is null and the container policy is zero. File ownership is therefore present and empty, with no cut-list or weldment property scope. Section-level validation continues to check physical owner identity and XML independently.

The manager SHA-256 for the five native fixtures is `22ecc7dd4564532e71f54ca4b59e9aee9c6e98c62a2f9c7fecc6fe72d793134e`. Production uses parsed fields, leaving the digest as a reproducibility reference. The P03 contrast has a 138-byte manager with a concrete cut-list owner and two empty maps. Its previous qualified shape remains supported.

Run the public process regression on the committed native capture using Python 3.14.

```text
python -I -B re/tooling/sw2026/part_text/CheckSketchOnlyProps.py re/automation/PairedCaptures/P02/solidworks-4a9e35f34a39
```

All five archives pass the property and configuration provenance checks. An altered policy flag, wrong file owner and trailing data each retain the diagnostic while preserving the source model. The same canonical source decoder, run against a disjoint ten P02 reopens from two separately sealed checkpoints, transitions all ten from unsupported to complete. Eight P03 reopens remain complete. All 18 compared neutral documents retain exactly the same non-property content. Other diagnostics and independent semantic qualification remain separate.
