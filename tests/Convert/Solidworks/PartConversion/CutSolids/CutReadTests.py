from io import BytesIO

from pytest import mark as MarkTests, raises as ExpectError

from convert import open_document as OpenDocument, write_document as WriteDocument
from convert.adapters.solidworks.Core.Preparation.PrepareNative import PrepareNative
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp
from interchange.Features.FeatureExtrude import ExtrudeEnd, ExtrudeFeature
from interchange.geometry.Models.Selection import SelectPathElem
from tests.Convert.Solidworks.PartConversion.CutSolids.CheckCutMass import (
    CheckCutMass,
    CheckCutReceipt,
    CheckLooseMass,
)
from tests.Convert.Solidworks.PartConversion.CutSolids.CheckCutShape import (
    CheckCutShape,
)
from tests.Convert.Solidworks.PartConversion.CutSolids.MakeCutInput import (
    KMajorNotch,
    MakeCutInput,
)
from tests.Convert.Solidworks.StockCut.MakeCutDoc import (
    CutCase,
    KCutCases,
    KMeasuredCuts,
)


# the selected stock keeps its original atom while its final feature changes to a depthless through cut
def AssertCutOwner(Document: CadDocument, Request: CutCase) -> None:
    First, Other, Cutter = (
        Entry for Entry in Document.feature_timeline if Entry.operation is not None
    )
    Front, Right = Request.StocksValue
    assert (First.name, Other.name, Cutter.name) == (
        Front.FeatureName,
        Right.FeatureName,
        Request.CutNames[1],
    )
    assert First.operation == Other.operation == BooleanOp.KCreate
    assert Cutter.operation == BooleanOp.KCutOperation
    Shape = Cutter.definition
    assert isinstance(Shape, ExtrudeFeature)
    assert Shape.end_condition == ExtrudeEnd.KThroughAll
    assert Shape.length is None and not Shape.reversed
    assert (
        First.id in Cutter.input_feature_ids
        and Other.id not in Cutter.input_feature_ids
    )
    (Choice,) = (
        Entry for Entry in Document.selections if Entry.id in Cutter.selection_ids
    )
    assert Choice.path == (SelectPathElem("feature", First.id, "body"),)
    for AtomId, (Solid, Owner) in enumerate(
        zip(Document.bodies, (Cutter, Other), strict=True), start=101
    ):
        assert (
            Solid.id == f"sldprt:body:{AtomId}" and Solid.final_feature_id == Owner.id
        )
        assert Solid.attributes["native_body_atom_id"] == AtomId


# asking for the shape must preserve the same selected body and two independent length drivers
def ReadCutSolid(Payload: bytes, Request: CutCase) -> CadDocument:
    Document = OpenDocument(Payload, source_format="solidworks.sldprt")
    Design = OpenDocument(
        Payload, source_format="solidworks.sldprt", include_brep=False
    )
    assert Design.brep is None and not Design.brep_payloads
    assert Document.brep is not None and not Document.brep_payloads
    assert (
        Design.parameters == Document.parameters
        and Design.sketches == Document.sketches
    )
    assert (
        Design.feature_timeline == Document.feature_timeline
        and Design.selections == Document.selections
    )
    for Stock, Solid in zip(Design.bodies, Document.bodies, strict=True):
        assert Stock.id == Solid.id and Stock.final_feature_id == Solid.final_feature_id
        assert Stock.topology.volume is None and Stock.topology.surface_area is None
        assert "solidworks.body_centroid_mm" not in Stock.attributes
    AssertCutOwner(Document, Request)
    Result, Untouched = Document.bodies
    Angle = CheckCutMass(Result, Request)
    CheckLooseMass(Untouched, Request.StocksValue[1])
    CheckCutShape(Document.brep, Document.bodies, Request, Angle)
    return Document


# reconstruction must preserve the selected stock without releasing any archive beyond the measured digest
@MarkTests.parametrize("Quick", (False, True))
@MarkTests.parametrize("Request", (*KCutCases, KMajorNotch))
def TestCutSolid(Request: CutCase, Quick: bool) -> None:
    Payload, Options = MakeCutInput(Request, Quick)
    Document = ReadCutSolid(Payload, Request)
    Replay = CadDocument.from_json(Document.to_json())
    assert Replay == Document
    Candidate = PrepareNative(Replay, BytesIO(), Request.WrittenAt, Options)
    assert Candidate.BytesValue == Payload
    if Quick or Request not in KMeasuredCuts:
        Refused = BytesIO(b"untouched")
        with ExpectError(ValueError, match="no unique exact native measurement"):
            _ = WriteDocument(
                Replay,
                Refused,
                destination_format="solidworks.sldprt",
                values=Options.values,
            )
        assert Refused.getvalue() == b"untouched" and Refused.tell() == 0
    else:
        CheckCutReceipt(Replay.bodies, Request)
        Output = BytesIO()
        Result = WriteDocument(
            Replay,
            Output,
            destination_format="solidworks.sldprt",
            values=Options.values,
        )
        assert (
            Result.vendor_loadable and Result.application_usable and not Result.dropped
        )
        assert Output.getvalue() == Payload
