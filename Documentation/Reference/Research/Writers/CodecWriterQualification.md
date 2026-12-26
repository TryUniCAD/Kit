# Qualify a measured SOLIDWORKS part writer case

Use this procedure for a public `.sldprt` writer contract in research codec promotion.
Run the measured cases in a POSIX environment. The qualification container already provides this environment.

1. Select at least two independent samples. Record a feature history value and a driving parameter value for each sample.
2. Select the output filename. Keep the exact neutral document name and the `.SLDPRT` extension used for measurement.
3. Use `C:\KitSdkCandidates\` followed by that exact filename as the encoded native locator.
4. Prepare each generated archive for its locator and creation epoch. Use [the preparation tool](../../../../re/tooling/sw2026/PreparePlainPartEvidence.py).
5. Measure each archive separately under the [CAD success criteria](../../Operations/CadSuccessCriteria.md).
6. Store each CLI measurement envelope as a tracked JSON file under `re/`, `examples/`, or `tests/`.
7. Record the sample hash, the semantic expectations, and the `native_measurement` fields for each contract case.

The measurement envelope has a `written_at` creation epoch and a `receipt` object.
Use the passing receipt for the exact archive generated in step 4.

| Field under `native_measurement` | Value |
| --- | --- |
| `file` | Repository-relative path to the measurement envelope |
| `sha256` | SHA-256 digest of the complete envelope file |
| `output_basename` | Exact destination filename used for the measurement |
| `native_locator` | Exact encoded locator under `C:\KitSdkCandidates\` |
| `archive_sha256` | Digest of the measured archive in the envelope's `receipt.builds` list |

Each case must select a distinct archive digest. Cases can reference the same envelope when the receipt covers several archives.
Qualification reads the committed envelope and mounts a verified copy read-only. Regression replay verifies and stages the checkout copy.
Both paths pass the envelope to `kit convert --native-measurement` and check the result against the selected archive digest and length.
Qualification then uses the pinned reference decoder to check feature history and driving parameters.
Regression replay applies the contract's same semantic checks through the checkout decoder.

Run `python re/automation/CodecPromotion/CheckContract.py CONTRACT.json` from a prepared POSIX checkout to replay the generated contract.
On POSIX, the public CLI writes to a temporary host path and encodes the measured locator from its exact basename.
See [the destination gotcha](../../../Gotchas/Research/Encoder/MeasuredWriterQualificationLocator.md) for platform behavior.

The `research_candidate` stage and other format contracts keep their existing case fields.
See [measured part publication](../../../Changes/Solidworks/Construction/SolidworksMeasuredPartPublication.md) for the public writer's scope and receipt requirements.
