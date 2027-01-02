# Generated SOLIDWORKS parts in the Python SDK

Use `convert` for files or streams and `write_document` for a model in memory. Both routes use the [generated part dimensions](SolidworksPartConversion.md) and require the complete measured archive at the point of publication.

## Export and restore

Use an empty, writable, seekable stream at position zero for measured JSON. Binary and text streams are supported. For a native part use a binary stream and the original final destination. The SDK rejects conflicting JSON fields and changes to a measured projection during import. This includes explicit configuration reads. See [the JSON boundary](../../../Gotchas/Conversion/Solidworks/Readers/Measurement/MeasuredJsonBoundary.md).

Pass a measurement envelope to `convert` in `write_values` or to `write_document` in `values`. The envelope contains the integer creation epoch under `written_at` and the complete native report under `receipt`. Supply the envelope for the input file on export and the one for the requested result on restoration.

```python
from io import BytesIO

from convert import convert, open_document, write_document

evidence = {"solidworks_native_measurement": source_envelope}
result = convert(source_path, json_path, write_values=evidence)
model = open_document(json_path)
stream = BytesIO()
restored = write_document(
    model,
    stream,
    destination_format="solidworks.sldprt",
    values={**evidence, "final_destination": model.metadata["solidworks.part_locator"]},
    allow_carrier=False,
)
```

Here `source_path` is a generated part and `json_path` is a separate Kit JSON destination. A stream needs the final Windows part locator. A file destination supplies the locator directly. Use an empty, seekable binary stream for a native file.

The measured export uses a strict [design-only read](../../../Gotchas/Solidworks/Archive/GeneratedCirclesNeedDesignOnlyReads.md). For typed export, call `open_document(source_path, include_brep=False)` before `write_document`. The registered part writer must reproduce the source exactly before Kit removes native state. The exported JSON retains the editable model and its original dimensions, locator, epoch and digest. JSON usability describes the interchange file only.

## Change a driver

Select IDs from `model.parameters` where `expression is None`. Use the existing units. For a generated quarter-arc sweep, the sketch drivers are section diameter and path radius in millimetres. This edit leaves the density unchanged.

```python
from convert.api.EditPartSizes import EditPartSizes

section, path = (sketch.parameter_ids[0] for sketch in model.sketches)
edited = EditPartSizes(model, {section: 11.426, path: 41.297})
output = BytesIO()
result = write_document(
    edited,
    output,
    destination_format="solidworks.sldprt",
    values={
        "solidworks_native_measurement": target_envelope,
        "final_destination": target_locator,
    },
    allow_carrier=False,
)
```

The example requires the measured near sweep as input and the measured wide sweep's exact locator and envelope as output. The edit returns a new document. It updates dimensions, corresponding sketch geometry, dependent depth, feature values and stock selections as applicable. Empty changes, unknown or derived IDs, nonpositive values and inconsistent existing dimensions are errors. Input and edited documents must pass validation. Restoring a part separately checks the original and edited projections, then requires exact native evidence for the result. A successful edit alone cannot authorize a native write.

## Evidence and limits

The public `convert` and `write_document` entry points pass options to the qualified conversion layer. That layer checks the measurement option before selecting a concrete writer. It delegates unmeasured requests to the standard engine and propagates validation failures from selected routes. See the [API dependency finding](https://github.com/TryUniCAD/Kit/blob/19a0a0d5b13f08810920af22ccb0539acc86cce4/Documentation/Gotchas/Conversion/Runtime/QualifiedSdkAdapterSelection.md) from the related SDK branch.

The [measured through-all cut](../../../Gotchas/Conversion/Solidworks/MeasuredThroughCutJson.md) retains its explicit end condition without a numeric length. Both JSON guards receive the proof only for the current export of that projection. This does not qualify generic depthless writes.

The [earlier conversion record](../../../../re/solidworks/records/PartConversion2026.md) reports measurements for 11 of 28 generated examples across seven additional families using stock zlib. Shells have no qualified result. [Different compressor output](../../../Gotchas/Solidworks/Archive/FileHashDependsOnCompressor.md) requires its own measurement. The SDK cannot make arbitrary vendor files, assemblies or drawings writable.

[SDK integration cases](../../../../tests/Convert/Solidworks/PartConversion/GeneratedSdkTests.py) invoke the [offline driver](../../../../re/tooling/sw2026/CheckPartSdk.py) through the shared suite. They require both public routes to agree, check each pending digest against the request inventory, exercise 61 individual changes and compare a two-driver edit with the wide sweep. For unmeasured examples only the research process constructs an internal comparison model after testing public refusal. The public SDK has no fallback. The generated examples and earlier receipts do not provide new SDK acceptance. Candidate execution and independent native validation remain outstanding.

Candidate `a29ed1623b136691c6d7afab410cbd09189faf6f` at head `f126fcf8baefbbce2b13ebb4dcf4bcda06501f2d` failed [six measured SDK comparisons](https://github.com/TryUniCAD/Kit/actions/runs/53293401174/job/165043203697). The driver now compares matching input forms and checks that only the source path differs across forms. Queue acceptance remains open. See [measured SDK input labels](../../../Gotchas/Conversion/Solidworks/Readers/Measurement/MeasuredSdkInputLabels.md) for the comparison rule.

## First write in a fresh process

The [ordinary writer import boundary](../../../Gotchas/Conversion/Runtime/OrdinaryWriterImports.md) also applies to the measured through-cut route. Load the dispatch and projection modules with the public write API. Delaying the dispatch import until the first request with values would open a Python source file under the write guard. Look up the already loaded registry and write-value builder inside the qualified functions so a CLI-first import can finish before the SDK is used.

Keep the [guarded public paths](../../../../re/solidworks/EncoderBoundary/CheckQualifiedPublication.py) and the [plain writer worker](../../../../re/tooling/sw2026/CheckMeasuredPartWriter.py) in queue acceptance. Earlier Windows exports predate the integration of these import changes.

## Second queue attempt

At head `15ac4ec442bd4a44ba27d9f56ea6ccd55537b7ad`, [candidate `50d62ffa6e6c0bb4e284bb9a4afa24d289a48702`](https://github.com/TryUniCAD/Kit/actions/runs/53297868271) passed all 13 SDK, field and stream cases on Linux and all 13 in [file compatibility](https://github.com/TryUniCAD/Kit/actions/runs/53297868334). The queue timed out while the [board script scan](https://github.com/TryUniCAD/Kit/actions/runs/53297868271/job/165056825638) remained active. No queue acceptance is claimed. Windows Python 3.13.0 with the host compressor restored 13 existing measured archives from both bytes and anonymous streams. All 26 direct and typed JSON pairs matched and all 26 regenerated files matched their original bytes. Only `source.path` differed between transports. There was no new SOLIDWORKS session.

## Third queue attempt

At head `2f680eb7e159e7ef079fe4c7efc6c9586d091729`, [candidate `bd4d21699cdf7d0bdb0ac909b0e26087b72c6f2c`](https://github.com/TryUniCAD/Kit/actions/runs/53302109692) again passed all 13 selected cases on Linux and all 13 in [file compatibility](https://github.com/TryUniCAD/Kit/actions/runs/53302109671). The queue timed out on 2027-01-02 at 13:42 UTC with the [board script scan](https://github.com/TryUniCAD/Kit/actions/runs/53302109692/job/165070092793) still active. The candidate did not merge. No new SOLIDWORKS session ran.

## Accepted offline delivery

[Scoped approval](https://github.com/TryUniCAD/Kit/pull/987#pullrequestreview-6590618657) covered excerpts at `ca75aef3b45897f795e4e9d8108a9b8dbb69e4bf`. [Queue acceptance](https://github.com/TryUniCAD/Kit/actions/runs/53313764344) passed at `fc668f118709c5cbc473e6dee50c85402712d09d`. The accepted [main revision](https://github.com/TryUniCAD/Kit/commit/fc668f118709c5cbc473e6dee50c85402712d09d) is `fc668f118709c5cbc473e6dee50c85402712d09d`.

On Windows Python 3.13.0 with the host compressor, SDK `15ac4ec442bd4a44ba27d9f56ea6ccd55537b7ad` reproduced 13 measured archives from both bytes and anonymous streams. All 26 direct and typed JSON pairs matched and all 26 native restores were byte exact. The two transports differed only in `source.path`. The queue passed 13 selected Linux cases and 13 file compatibility cases, including the seven family checks. No new SOLIDWORKS session or family qualification.

linux call records (13 passed) · [Report 18471619823](https://github.com/TryUniCAD/Kit/actions/runs/53313764344/artifacts/18471619823) · [Report 18472431828](https://github.com/TryUniCAD/Kit/actions/runs/53313764344/artifacts/18472431828) · [Report 18471764602](https://github.com/TryUniCAD/Kit/actions/runs/53313764344/artifacts/18471764602) · [Report 18471408966](https://github.com/TryUniCAD/Kit/actions/runs/53313764344/artifacts/18471408966) · [Report 18472896145](https://github.com/TryUniCAD/Kit/actions/runs/53313764344/artifacts/18472896145) · [Report 18471962248](https://github.com/TryUniCAD/Kit/actions/runs/53313764344/artifacts/18471962248) · [Report 18472317240](https://github.com/TryUniCAD/Kit/actions/runs/53313764344/artifacts/18472317240) · [Report 18472492112](https://github.com/TryUniCAD/Kit/actions/runs/53313764344/artifacts/18472492112) · [Report 18471942636](https://github.com/TryUniCAD/Kit/actions/runs/53313764344/artifacts/18471942636) · [Report 18470974521](https://github.com/TryUniCAD/Kit/actions/runs/53313764344/artifacts/18470974521) · [Report 18471159784](https://github.com/TryUniCAD/Kit/actions/runs/53313764344/artifacts/18471159784) · [Report 18472332100](https://github.com/TryUniCAD/Kit/actions/runs/53313764344/artifacts/18472332100) · [Report 18471578002](https://github.com/TryUniCAD/Kit/actions/runs/53313764344/artifacts/18471578002)

native call records (13 passed) · [Report 18471019036](https://github.com/TryUniCAD/Kit/actions/runs/53313764355/artifacts/18471019036) · [Report 18472665897](https://github.com/TryUniCAD/Kit/actions/runs/53313764355/artifacts/18472665897) · [Report 18472602798](https://github.com/TryUniCAD/Kit/actions/runs/53313764355/artifacts/18472602798) · [Report 18472776063](https://github.com/TryUniCAD/Kit/actions/runs/53313764355/artifacts/18472776063) · [Report 18471189582](https://github.com/TryUniCAD/Kit/actions/runs/53313764355/artifacts/18471189582) · [Report 18471653146](https://github.com/TryUniCAD/Kit/actions/runs/53313764355/artifacts/18471653146) · [Report 18470709828](https://github.com/TryUniCAD/Kit/actions/runs/53313764355/artifacts/18470709828) · [Report 18471759488](https://github.com/TryUniCAD/Kit/actions/runs/53313764355/artifacts/18471759488)
