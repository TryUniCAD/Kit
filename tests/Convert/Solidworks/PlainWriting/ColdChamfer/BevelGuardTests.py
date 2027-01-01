from dataclasses import replace as ReplaceValue
from io import BytesIO
from json import loads as LoadJson
from typing import cast as CastValue

from pytest import raises as ExpectError

from convert import write_document as WriteDocument
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from convert.api.SetChamferPair import SetChamferPair
from tests.Convert.Solidworks.EdgeChamfers.MakeChmfDoc import KMeasuredChmfs
from tests.Convert.Solidworks.PlainWriting.ColdChamfer.MakeBevelCase import (
    MakeBevelCase,
)
from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import KMeasureRoot


# changing mode must reject invalid dimensions and inconsistent face ownership before constructing an editable result
def TestBevelGuards() -> None:
    Model, _ = MakeBevelCase(KMeasuredChmfs[0])
    for Invalid in (None, 0.0, -1.0, 4.875, 100.0, float("inf"), float("nan")):
        with ExpectError(ValueError):
            _ = SetChamferPair(Model, Invalid, True)
    with ExpectError((TypeError, ValueError)):
        _ = SetChamferPair(Model, True, False)
    with ExpectError(TypeError, match="boolean"):
        _ = SetChamferPair(Model, 8.375, CastValue(bool, 1))
    Paired = SetChamferPair(Model, 8.375, True)
    with ExpectError(ValueError):
        _ = SetChamferPair(Paired, 7.125, False)
    EdgePick, FacePick = Model.selections
    assert FacePick.point is not None
    Opposite = ReplaceValue(FacePick, point=ReplaceValue(FacePick.point, x=-21.375))
    with ExpectError(ValueError):
        _ = SetChamferPair(
            ReplaceValue(Model, selections=(EdgePick, Opposite)), 8.375, True
        )


# a correct target shape cannot excuse forged source identity or evidence from another family
def TestBevelProof() -> None:
    Model, _ = MakeBevelCase(KMeasuredChmfs[0])
    Expected, Values = MakeBevelCase(KMeasuredChmfs[1])
    Edited = SetChamferPair(Model, 8.375, True)
    Forged = ReplaceValue(Edited, source=Expected.source)
    Output = BytesIO(b"untouched")
    with ExpectError(ValueError, match="regenerated source"):
        _ = WriteDocument(
            Forged, Output, destination_format="solidworks.sldprt", values=Values
        )
    assert Output.getvalue() == b"untouched" and Output.tell() == 0
    Report = (
        KMeasureRoot / "re/solidworks/measurements/2026/SdkColdEllipseReceipt01.json"
    )
    Wrong = {
        "written_at": KMeasuredChmfs[1].WrittenAt,
        "receipt": LoadJson(Report.read_bytes()),
    }
    with ExpectError(ValueError, match="no unique exact native measurement"):
        _ = WriteDocument(
            Edited,
            Output,
            destination_format="solidworks.sldprt",
            values={**Values, KPartMeasureOpt: Wrong},
        )
    assert Output.getvalue() == b"untouched" and Output.tell() == 0
    for Invalid in (None, False, 1, "true"):
        Altered = ReplaceValue(
            Edited,
            metadata={**Edited.metadata, "solidworks.chamfer_face_swapped": Invalid},
        )
        with ExpectError(ValueError):
            _ = WriteDocument(
                Altered, Output, destination_format="solidworks.sldprt", values=Values
            )
        assert Output.getvalue() == b"untouched" and Output.tell() == 0
