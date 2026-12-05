from json import dumps as DumpJson, loads as LoadJson
from pathlib import Path as FilePath

from pytest import mark as MarkTests, raises as RaisesError

from convert import open_document as OpenDocument
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.adapters.Fusion.State.DecodeState import DecodeState
from convert.adapters.Fusion.State.EncodeState import EncodeState


# saved form archives exercise the complete native document state through the public json representation
@MarkTests.parametrize("CaseName", ("PlaneFirst", "PlaneSecond", "PlaneReopened"))
def TestFormState(CaseName: str) -> None:
    Source = (
        FilePath(__file__).parents[4]
        / "re/Fusion/LocalOracle/ActSlack/Saves"
        / f"{CaseName}.f3d"
    )
    RawValue = Source.read_bytes()
    Model = ReadDocument(RawValue)
    State = EncodeState(Model)
    WireValue = DumpJson(State, sort_keys=True, allow_nan=False)
    assert Model.Forms and Model.Bodies and Model.Snapshots
    assert DecodeState(LoadJson(WireValue)) == Model
    assert EncodeState(DecodeState(State)) == State
    assert DumpJson(EncodeState(ReadDocument(RawValue)), sort_keys=True) == WireValue
    with RaisesError(ValueError, match="Unknown native Fusion entity class"):
        _ = OpenDocument(Source)
