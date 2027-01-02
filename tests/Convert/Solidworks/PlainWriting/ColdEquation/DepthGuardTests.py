from dataclasses import replace as ReplaceValue
from io import BytesIO
from json import loads as LoadJson
from pathlib import Path as FilePath
from typing import cast as CastValue

from pytest import raises as ExpectError

from convert import convert as ConvertFile, write_document as WriteDocument
from convert.adapters.solidworks.Core.Writing.Measured.PartMeasureOpt import (
    KPartMeasureOpt,
)
from convert.api.EditPartSizes import EditPartSizes
from convert.api.SetDepthLink import SetDepthLink
from tests.Convert.Solidworks.PlainWriting.ColdEquation.MakeDepthCase import (
    MakeDepthCase,
)
from tests.Convert.Solidworks.PlainWriting.MakeColdSource import MakeColdSource
from tests.Convert.Solidworks.PlainWriting.MeasurePlainDoc import KMeasureRoot


# stale equations and unrelated projections must never gain the authority of a measured rectangle during a role change
def TestDepthGuards(TmpPath: FilePath) -> None:
    Model, _, _, _ = MakeDepthCase(TmpPath, False)
    with ExpectError(TypeError, match="boolean"):
        _ = SetDepthLink(Model, CastValue(bool, 1))
    with ExpectError(ValueError, match="already"):
        _ = SetDepthLink(Model, False)
    Linked = SetDepthLink(Model, True)
    with ExpectError(ValueError, match="already"):
        _ = SetDepthLink(Linked, True)
    WidthId = Linked.sketches[0].parameter_ids[0]
    Wider = EditPartSizes(Linked, {WidthId: 47.875})
    Stale = ReplaceValue(
        Wider,
        parameters=tuple(
            Previous if Previous.expression is not None else Current
            for Previous, Current in zip(
                Linked.parameters, Wider.parameters, strict=True
            )
        ),
        feature_timeline=Linked.feature_timeline,
    )
    with ExpectError(ValueError):
        _ = SetDepthLink(Stale, False)
    Source, Envelope, _, _ = MakeColdSource(TmpPath, "Skew")
    Polygon = ConvertFile(
        Source, TmpPath / "Polygon.json", write_values={KPartMeasureOpt: Envelope}
    )
    with ExpectError(ValueError):
        _ = SetDepthLink(Polygon.document, True)


# matching dimensions must never substitute for the original archive identity or the target measurement
def TestDepthProof(TmpPath: FilePath) -> None:
    Model, Values, _, After = MakeDepthCase(TmpPath, False)
    Linked = SetDepthLink(Model, True)
    Forged = ReplaceValue(Linked, source=ReplaceValue(Linked.source, sha256=After))
    Output = BytesIO()
    with ExpectError(ValueError):
        _ = WriteDocument(
            Forged, Output, destination_format="solidworks.sldprt", values=Values
        )
    assert not Output.getvalue()
    Report = (
        KMeasureRoot / "re/solidworks/measurements/2026/SdkColdEllipseReceipt01.json"
    )
    Wrong = {"written_at": 1795164000, "receipt": LoadJson(Report.read_bytes())}
    with ExpectError(ValueError, match="no unique exact native measurement"):
        _ = WriteDocument(
            Linked,
            Output,
            destination_format="solidworks.sldprt",
            values={**Values, KPartMeasureOpt: Wrong},
        )
    assert not Output.getvalue()
