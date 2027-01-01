from hashlib import sha256 as ShaDigest
from pathlib import Path as FilePath

from convert import convert as ConvertDoc
from convert import open_document as OpenDoc
from interchange import (
    CadDocument,
    CadSource,
    Configuration,
    Parameter,
    ParameterValue,
    ValueKind,
)


# a named length lets new users check real data without supplying a vendor file
def SaveWidth() -> None:
    Recipe = FilePath(__file__)
    Document = CadDocument(
        source=CadSource(
            "python", Recipe.name, ShaDigest(Recipe.read_bytes()).hexdigest()
        ),
        configurations=(Configuration("default", "Default", active=True),),
        parameters=(
            Parameter("width", "Width", ParameterValue(25.0, ValueKind.LENGTH, "mm")),
        ),
        support_planes=(),
        sketches=(),
        selections=(),
        feature_timeline=(),
        bodies=(),
    )
    Result = ConvertDoc(
        Document.to_json().encode("utf-8"),
        "Width.json",
        source_format="interchange.json",
        allow_carrier=False,
    )
    print(Result.source_format, "->", Result.destination_format)
    print(Result.output.path, Result.output.bytes_written, "bytes")
    for Transfer in Result.transfers:
        print(Transfer.capability.value, Transfer.mode.value)
    Saved = OpenDoc("Width.json")
    if Saved != Document:
        raise ValueError("The saved document differs from the original")
    Width = Saved.parameters[0]
    print(Width.name, Width.value.value, Width.value.unit)


if __name__ == "__main__":
    SaveWidth()
