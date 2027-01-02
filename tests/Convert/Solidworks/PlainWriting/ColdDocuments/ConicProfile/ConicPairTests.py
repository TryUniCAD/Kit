from hashlib import sha256 as CalcSha
from io import BytesIO
from pathlib import Path as FilePath

from pytest import mark as MarkTests

from convert import convert as ConvertFile
from convert import open_document as OpenDocument, write_document as WriteDocument
from tests.Convert.Solidworks.PlainWriting.ColdDocuments.ConicProfile.ChangeProfile import (
    ChangeProfile,
)
from tests.Convert.Solidworks.PlainWriting.ColdDocuments.ConicProfile.MakeConicCase import (
    MakeConicCase,
)


# changing either profile in both directions must reproduce its measured part and restore the original from portable json
@MarkTests.parametrize("Ellipse", (False, True))
@MarkTests.parametrize("Second", (False, True))
def TestConicPair(TmpPath: FilePath, Ellipse: bool, Second: bool) -> None:
    Model, Original = MakeConicCase(Ellipse, Second)
    Expected, Values = MakeConicCase(Ellipse, not Second)
    Before = Model.to_json()
    Edited = ChangeProfile(Model, Expected)
    assert Model.to_json() == Before and Edited.source == Model.source
    assert all(
        Edited.metadata[Field] == Value for Field, Value in Model.metadata.items()
    )
    Target = TmpPath / "Editable.json"
    _ = Target.write_text(Edited.to_json(), encoding="utf-8")
    Output = BytesIO()
    Result = ConvertFile(
        Target,
        Output,
        destination_format="solidworks.sldprt",
        allow_carrier=False,
        write_values=Values,
    )
    assert Result.vendor_loadable and Result.application_usable and not Result.dropped
    assert CalcSha(Output.getvalue()).hexdigest() == Expected.source.sha256
    Fresh = ConvertFile(
        Output.getvalue(),
        TmpPath / "Reopened.json",
        source_format="solidworks.sldprt",
        allow_carrier=False,
        write_values=Values,
    )
    assert not Fresh.dropped and Fresh.document.to_json() == Expected.to_json()
    Restored = ChangeProfile(OpenDocument(Target), Model)
    assert Restored.to_json() == Before
    Stream = BytesIO()
    Written = WriteDocument(
        Restored,
        Stream,
        destination_format="solidworks.sldprt",
        allow_carrier=False,
        values=Original,
    )
    assert (
        Written.vendor_loadable and Written.application_usable and not Written.dropped
    )
    assert CalcSha(Stream.getvalue()).hexdigest() == Model.source.sha256
