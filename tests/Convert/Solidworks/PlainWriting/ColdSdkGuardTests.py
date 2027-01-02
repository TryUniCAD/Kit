from io import BytesIO
from pathlib import Path as FilePath

from pytest import raises as ExpectError

from convert import convert as ConvertFile
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from tests.Convert.Solidworks.PlainWriting.MakeColdSource import MakeColdSource


# proof and alias failures must leave both the live source and every destination intact
def TestSdkGuards(TmpPath: FilePath) -> None:
    Source, Envelope, _, NameValue = MakeColdSource(TmpPath, "Skew")
    Values = {KPartMeasureOpt: Envelope}
    Target = TmpPath / "Model.json"
    _ = Target.write_bytes(b"untouched")
    with ExpectError(ValueError):
        _ = ConvertFile(
            Source,
            Target,
            overwrite=True,
            write_values={KPartMeasureOpt: {**Envelope, "written_at": 1}},
        )
    with ExpectError(ValueError, match="strict read"):
        _ = ConvertFile(
            Source, Target, strict=False, overwrite=True, write_values=Values
        )
    assert Target.read_bytes() == b"untouched"
    _ = ConvertFile(Source, Target, overwrite=True, write_values=Values)
    Original = Target.read_bytes()
    with ExpectError(ValueError, match="different files"):
        _ = ConvertFile(
            Target,
            Target,
            destination_format="solidworks.sldprt",
            overwrite=True,
            write_values=Values,
        )
    assert Target.read_bytes() == Original
    Output = BytesIO()
    Locator = rf"C:\KitSdkCandidates\{NameValue}"
    for Prefix, Expected in (
        (
            b'{"metadata":{"kit.research_read_status":"unqualified"},',
            "Repeated SOLIDWORKS JSON field",
        ),
        (
            b'{"Metadata":{"kit.research_read_status":"unqualified"},',
            "lost or changed fields",
        ),
    ):
        with ExpectError(ValueError, match=Expected):
            _ = ConvertFile(
                Prefix + Original[1:],
                Output,
                source_format="interchange.json",
                destination_format="solidworks.sldprt",
                write_values={**Values, "final_destination": Locator},
            )
        assert Output.getvalue() == b""
    with ExpectError(ValueError, match="final destination"):
        _ = ConvertFile(
            Target, Output, destination_format="solidworks.sldprt", write_values=Values
        )
    assert Output.getvalue() == b""
