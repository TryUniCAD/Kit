# Read and write a neutral document

## Purpose

Separate the read operation from the write operation.
Use this procedure when your application must inspect the neutral document before writing.

## Before you start

- Complete the [installation procedure](Install.md).
- Copy the [sample cuboid](../../re/Fusion/WriterMeasurement/edited.f3d) into an empty working directory.
- Use Python in the SDK environment. Reserve `Saved.json` for the new model.
- Identify the document information required by the task.

JSON output is Kit interchange data. It supplies no independent evidence about a native CAD application.

## Procedure

Read the part and inspect its [document model](../Reference/Model/Document.md) before writing.
Run the examples in the same Python session.

```python
from convert import (
    open_document,
    write_document,
)

# inspect the model before use
Model = open_document(
    "edited.f3d"
)
print(len(Model.bodies))
```

Expect one body. Stop if the count differs.
Write the model to the unused destination.

```python
# keep evidence for each write
Result = write_document(
    Model,
    "Saved.json",
    allow_carrier=False,
)
print(Result.adapter)
```

The writer should report `interchange.json`.
[Evaluate the returned result](InspectResult.md#read-a-python-result) before using the output.

For SOLIDWORKS input, require explicit decoded sketch supports and resolved inch dimensions and equation dependencies.
A successful read can retain unresolved evidence that prevents writing.
See [the source support restriction](../Changes/Research/SolidWorksSupportWriteGate.md).

For an already measured straight-line Boss, follow the
[typed SOLIDWORKS procedure](../Changes/Solidworks/Construction/MeasuredDocumentWrites.md)
to write the editable Kit JSON model or rebuild its measured native part.
Use `convert` for external JSON that still needs checks on its original fields.

## Options

`open_document` accepts reader options.
It does not accept `overwrite` or `allow_carrier`.
`write_document` accepts writer options.
Its adapter-specific mapping is named `values`, not `write_values`.

Keep `validate=True` when you write an inspected or modified document.
Model validation checks structural contracts.
It does not execute the vendor application or solve every modeling operation.

## Streams

Use an explicit format identifier for a stream without a filename.
The JSON adapter accepts a text destination.
Binary formats require a compatible binary destination.

```python
from io import StringIO

# keep this write in memory
Stream = StringIO()

# check the stream writer too
Result = write_document(
    Model,
    Stream,
    destination_format=(
        "interchange.json"
    ),
    allow_carrier=False,
)
print(Result.adapter)
print(len(Stream.getvalue()))
```

Expect `interchange.json` and a positive character count.
A character count can differ from the encoded byte count.

The stream write uses temporary storage before the output policy check.
After that check, the final write uses the caller's stream.
A short write can leave that stream partially changed.
The count check requires a returned count from the stream's `write()` method.
A return value of `None` bypasses that check.
Use a reliable count or independently verify the written content.
Do not assume that arbitrary streams support rollback.

## If the task fails

For an ambiguous writer, set `destination_format` explicitly.
For invalid model references, correct the model before writing again.
For unqualified SOLIDWORKS supports, keep the inspection evidence and resolve the native association before retrying.
Do not replace a fallback classification with an explicit-reference label without supporting evidence.
For a failed destination stream, create a fresh stream before retrying.
See [error recovery](Troubleshoot.md).

## Sources

- [Public signatures](../../src/convert/api/__init__.py)
- [Stream staging](../../src/convert/adapters/Staging/StreamStaging.py)
- [JSON writer](../../src/convert/adapters/json/Writer.py)
