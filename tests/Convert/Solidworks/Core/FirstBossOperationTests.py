from json import dumps as DumpJson, loads as LoadJson
from pathlib import Path as FilePath
from typing import cast as CastValue

from convert.api import open_document as OpenDocument
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Features.FeatureExtrude import ExtrudeFeature
from tests.Convert.Api.ApiTestPaths import KRootPath
from tests.Convert.Commands.CliProcess import CliProcess

# the independent depth edit preserves the saved typed boss identity and provenance
KDepthEdit = (
    KRootPath
    / "re/automation/PairedCaptures/P03/solidworks-db1390476325/P03-solidworks-edit-depth_mm-12.SLDPRT"
)

# the scoped cut keeps its own target and exercises the nonterminal example
KScopedCut = (
    KRootPath
    / "re/automation/PairedCaptures/P04/solidworks-c1986308375a/P04-solidworks-baseline-a.SLDPRT"
)


# the neutral base operation must describe the body creator while preserving its raw representation
def AssertBaseBoss(Document: CadDocument) -> None:
    assert (
        Document.source.sha256
        == "fbb7e64901270cb4e7e9e6906590d94cba12d0d94c13fbe3c25426513ae1df43"
    )
    (Boss,) = (Step for Step in Document.feature_timeline if Step.operation is not None)
    assert Boss.kind == FeatureKind.KExtrusion and Boss.operation == BooleanOp.KCreate
    assert (Boss.id, Boss.sketch_id) == ("sldprt:feature:34", "sldprt:sketch:26")
    assert Boss.input_feature_ids == ("sldprt:feature:26",)
    assert Boss.attributes["operation_code"] == 0
    assert Boss.attributes["family_code"] == 320
    assert Boss.attributes["schema_code"] == 192
    assert isinstance(Boss.definition, ExtrudeFeature)
    (Depth,) = (
        Value for Value in Document.parameters if Value.id in Boss.parameter_ids
    )
    assert (Depth.value.value, Depth.value.unit, Depth.owner_id) == (
        12.0,
        "mm",
        Boss.id,
    )
    (Body,) = Document.bodies
    assert Body.final_feature_id == Boss.id
    assert Boss.provenance is not None and Boss.provenance.native_id == "34"
    assert tuple(
        (Span.record_kind, Span.offset, Span.length) for Span in Boss.provenance.spans
    ) == (
        ("feature-record", 12224, 3037),
        ("operation-profile-reference", 12295, 2),
        ("extrusion-end-spec", 13280, 41),
        ("extrusion-depth-scalar", 14094, 8),
    )


# public sdk modes and the installed cli must agree on the measured base boss meaning
def TestDepthEdit(TmpPath: FilePath) -> None:
    Full = OpenDocument(KDepthEdit, strict=True)
    Design = OpenDocument(KDepthEdit, strict=True, include_brep=False)
    assert Full.brep is not None and Design.brep is None
    AssertBaseBoss(Full)
    AssertBaseBoss(Design)
    Result = CliProcess(TmpPath, "decode", str(KDepthEdit.resolve()))
    assert Result.returncode == 0 and not Result.stderr, Result.stderr
    Payload = CastValue(dict[str, object], LoadJson(Result.stdout))
    assert Payload["kind"] == "kit.decode" and Payload["partial"] is False
    AssertBaseBoss(CadDocument.from_json(DumpJson(Payload["document"])))


# a boss that is followed by a scoped cut must retain the existing selection path and operations
def TestScopedCut() -> None:
    Document = OpenDocument(KScopedCut, strict=True)
    assert (
        Document.source.sha256
        == "c1986308375aaf68ebac6f8de61e70a47b9b33535c94271bab2e4bd00504c59d"
    )
    Boss, Cut = (
        Step for Step in Document.feature_timeline if Step.operation is not None
    )
    assert (Boss.operation, Cut.operation) == (BooleanOp.KJoin, BooleanOp.KCutOperation)
    assert (Boss.attributes["operation_code"], Cut.attributes["operation_code"]) == (
        0,
        2,
    )
    assert Cut.input_feature_ids == (Boss.id, "sldprt:feature:35")
    assert Cut.attributes["native_selection_references"] == ((34, 101),)
    (Body,) = Document.bodies
    assert Body.final_feature_id == Cut.id
