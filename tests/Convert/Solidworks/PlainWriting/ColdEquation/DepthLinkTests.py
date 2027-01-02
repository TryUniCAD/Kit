from hashlib import sha256 as CalcSha
from io import BytesIO
from pathlib import Path as FilePath

from pytest import mark as MarkTests

from convert import convert as ConvertFile
from convert import open_document as OpenDocument, write_document as WriteDocument
from convert.api.SetDepthLink import SetDepthLink
from tests.Convert.Solidworks.PlainWriting.ColdEquation.CheckDepthRole import (
    CheckDepthRole,
)
from tests.Convert.Solidworks.PlainWriting.ColdEquation.MakeDepthCase import (
    MakeDepthCase,
)


# reversing a measured edit from fresh json must restore the original archive after both native inputs are gone
@MarkTests.parametrize("Linked", (False, True))
def TestDepthLink(TmpPath: FilePath, Linked: bool) -> None:
    Model, Values, Before, After = MakeDepthCase(TmpPath, Linked)
    Original = Model.to_json()
    Changed = SetDepthLink(Model, not Linked)
    assert Model.to_json() == Original
    assert Changed.source == Model.source and Changed.metadata == Model.metadata
    CheckDepthRole(Changed, not Linked)
    Target = TmpPath / "Changed.SLDPRT"
    Output = BytesIO()
    Written = WriteDocument(
        Changed,
        Output,
        destination_format="solidworks.sldprt",
        allow_carrier=False,
        values=Values,
    )
    assert (
        Written.vendor_loadable and Written.application_usable and not Written.dropped
    )
    _ = Target.write_bytes(Output.getvalue())
    assert CalcSha(Target.read_bytes()).hexdigest() == After
    PathValue = TmpPath / "Changed.json"
    Export = ConvertFile(Target, PathValue, allow_carrier=False, write_values=Values)
    assert not Export.dropped
    Target.unlink()
    Payload = PathValue.read_bytes()
    assert b"solidworks_source_bytes" not in Payload and b"$bytes" not in Payload
    Fresh = OpenDocument(PathValue)
    assert Fresh.source.sha256 == After and Fresh.parameters == Changed.parameters
    Reversed = SetDepthLink(Fresh, Linked)
    assert Reversed.source == Fresh.source and Reversed.metadata == Fresh.metadata
    _ = PathValue.write_text(Reversed.to_json(), encoding="utf-8")
    Stream = BytesIO()
    Restored = ConvertFile(
        PathValue,
        Stream,
        destination_format="solidworks.sldprt",
        allow_carrier=False,
        write_values=Values,
    )
    assert (
        Restored.vendor_loadable
        and Restored.application_usable
        and not Restored.dropped
    )
    assert CalcSha(Stream.getvalue()).hexdigest() == Before
