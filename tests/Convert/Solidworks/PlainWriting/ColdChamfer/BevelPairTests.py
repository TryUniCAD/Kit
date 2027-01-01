from hashlib import sha256 as CalcSha
from io import BytesIO
from pathlib import Path as FilePath

from pytest import mark as MarkTests

from convert import convert as ConvertFile
from convert import open_document as OpenDocument, write_document as WriteDocument
from convert.api.SetChamferPair import SetChamferPair
from tests.Convert.Solidworks.EdgeChamfers.MakeChmfDoc import KMeasuredChmfs
from tests.Convert.Solidworks.PlainWriting.ColdChamfer.MakeBevelCase import (
    MakeBevelCase,
)


# changing the distance count renumbers the chamfer and every reference to it while the stock and edge remain fixed
@MarkTests.parametrize("Paired", (False, True))
def TestBevelPair(TmpPath: FilePath, Paired: bool) -> None:
    Single, Double = KMeasuredChmfs
    Model, Original = MakeBevelCase(Double if Paired else Single)
    Expected, Values = MakeBevelCase(Single if Paired else Double)
    Before = Model.to_json()
    Edited = SetChamferPair(Model, None if Paired else 8.375, True)
    assert Model.to_json() == Before and Edited.source == Model.source
    assert all(
        Edited.metadata[Field] == Value for Field, Value in Model.metadata.items()
    )
    assert Edited.feature_timeline == Expected.feature_timeline
    assert Edited.bodies == Expected.bodies and Edited.parameters == Expected.parameters
    assert Edited.selections == Expected.selections
    assert Edited.selections[0].point == Model.selections[0].point
    assert Edited.selections[1].point != Model.selections[1].point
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
    Restored = SetChamferPair(OpenDocument(Target), 8.375 if Paired else None, True)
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
