from convert.Formats.Fusion.BodyInputs.BodyInput import BodyInputs
from convert.Formats.Fusion.BodyInputs.InputRefs import ReadInputPicks
from convert.Formats.Fusion.BodyInputs.ScaleControls import ReadScaleData
from convert.Formats.Fusion.RecordSpan import RecordSpan
from convert.Formats.Fusion.SelectionProxy import KSelectProxy, SelectCursor
from convert.Formats.Fusion.Topology.BodyPick import KCutPickMarker


# the authored list follows a validated uniform or per axis factor layout
def ReadScaleInputs(
    BulkData: bytes, Owners: dict[int, RecordSpan], FeatureId: int
) -> BodyInputs:
    Fields = ReadScaleData(BulkData, Owners, FeatureId)
    Cursor = SelectCursor(BulkData, Owners, Fields.ProxyId, KSelectProxy)
    Marker = Cursor.DataValue[-53:-49]
    if (
        Marker not in (b"\1\1\0\0", KCutPickMarker)
        or Cursor.DataValue[-41:-37] != Marker
    ):
        raise ValueError("Unsupported Fusion Scale input trailer markers")
    return BodyInputs(
        ReadInputPicks(
            BulkData,
            Owners,
            FeatureId,
            Fields.ProxyId,
            "input",
            4,
            CutTarget=Marker == KCutPickMarker,
        )
    )
