from hashlib import sha256 as CalcSha
from io import BytesIO

from pytest import raises as ExpectError

from convert import write_document as WriteDocument
from convert.api.EditPartSizes import EditPartSizes
from convert.api.SetChamferPair import SetChamferPair
from interchange.Features.FeatureKinds import ChamferFeature
from tests.Convert.Solidworks.EdgeChamfers.MakeChmfDoc import KMeasuredChmfs
from tests.Convert.Solidworks.PlainWriting.ColdChamfer.MakeBevelCase import (
    MakeBevelCase,
)


# the two first dimensions have distinct owners and only the boss depth should reposition the edge and face
def TestBevelSizes() -> None:
    Model, _ = MakeBevelCase(KMeasuredChmfs[0])
    Expected, Values = MakeBevelCase(KMeasuredChmfs[1])
    Double = SetChamferPair(Model, 8.375, True)
    Stock, Bevel = Double.feature_timeline
    (DepthId,) = Stock.parameter_ids
    First, Other = Bevel.parameter_ids
    Modified = EditPartSizes(Double, {DepthId: 20.0, First: 4.5, Other: 7.25})
    Shape = Modified.feature_timeline[1].definition
    assert type(Shape) is ChamferFeature and Shape.second_distance is not None
    assert Shape.distance.value == 4.5 and Shape.second_distance.value == 7.25
    assert all(
        PickValue.point is not None and PickValue.point.z == 10.0
        for PickValue in Modified.selections
    )
    Restored = EditPartSizes(Modified, {DepthId: 18.75, First: 4.875, Other: 8.375})
    assert Restored.to_json() == Double.to_json()
    SameFace = SetChamferPair(Model, 8.375, False)
    assert SameFace.selections[1].point == Model.selections[1].point
    assert SetChamferPair(SameFace, None, False).to_json() == Model.to_json()
    Stream = BytesIO()
    for Pending in (SameFace, Modified):
        with ExpectError(ValueError, match="no unique exact native measurement"):
            _ = WriteDocument(
                Pending, Stream, destination_format="solidworks.sldprt", values=Values
            )
        assert not Stream.getvalue()
    Result = WriteDocument(
        Restored, Stream, destination_format="solidworks.sldprt", values=Values
    )
    assert Result.vendor_loadable and Result.application_usable and not Result.dropped
    assert CalcSha(Stream.getvalue()).hexdigest() == Expected.source.sha256


# matching the original drivers after two edits must not discard a change to the signed distance face
def TestBevelFace() -> None:
    Model, Values = MakeBevelCase(KMeasuredChmfs[0])
    Paired = SetChamferPair(Model, 8.375, True)
    OtherFace = SetChamferPair(Paired, None, False)
    assert OtherFace.parameters == Model.parameters
    assert OtherFace.selections[1].point != Model.selections[1].point
    Stream = BytesIO()
    with ExpectError(ValueError, match="no unique exact native measurement"):
        _ = WriteDocument(
            OtherFace, Stream, destination_format="solidworks.sldprt", values=Values
        )
    assert not Stream.getvalue()
