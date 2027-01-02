from io import BytesIO
from math import isclose as IsClose

from pytest import mark as MarkTests, raises as ExpectError

from convert import open_document as OpenDocument, write_document as WriteDocument
from convert.api.SetChamferPair import SetChamferPair
from tests.Convert.Solidworks.EdgeChamfers.MakeChmfDoc import ChmfCase, KOfflineChmfs
from tests.Convert.Solidworks.PlainWriting.ColdChamfer.MakeBevelCase import (
    MakeBevelCase,
)


# the opposite corner and a cap edge must each select the adjacent face without qualifying unmeasured output
@MarkTests.parametrize(
    ("Request", "Second", "FacePoint"),
    (
        (KOfflineChmfs[0], 4.125, (7.625, 3.25, 15.5625)),
        (KOfflineChmfs[1], None, (25.75, 9.25, 6.1875)),
    ),
)
def TestBevelEdges(
    Request: ChmfCase,
    Second: float | None,
    FacePoint: tuple[float, float, float],
) -> None:
    Model, Values = MakeBevelCase(Request)
    Edited = SetChamferPair(Model, Second, True)
    Fresh = OpenDocument(Edited.to_json().encode(), source_format="interchange.json")
    EdgePick, FacePick = Fresh.selections
    assert EdgePick.point == Model.selections[0].point
    Point = FacePick.point
    assert Point is not None
    assert all(
        IsClose(Value, Wanted, rel_tol=0.0, abs_tol=1e-12)
        for Value, Wanted in zip((Point.x, Point.y, Point.z), FacePoint, strict=True)
    )
    Previous = Request.SetbacksValue[1] if Second is None else None
    assert SetChamferPair(Fresh, Previous, True).to_json() == Model.to_json()
    Stream = BytesIO()
    with ExpectError(ValueError, match="no unique exact native measurement"):
        _ = WriteDocument(
            Fresh, Stream, destination_format="solidworks.sldprt", values=Values
        )
    assert not Stream.getvalue()
