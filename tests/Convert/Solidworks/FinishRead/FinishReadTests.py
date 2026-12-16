from hashlib import sha256 as HashBytes
from json import loads as LoadJson
from pathlib import Path
from struct import pack_into as PackInto

import pytest as Pytest

from convert import open_document as OpenDocument
from convert.adapters.solidworks import SldprtArchive, build_sldprt as BuildSldprt
from convert.adapters.solidworks.Core.Adapter import KEYWORDS_STREAM as KeywordStream
from convert.adapters.solidworks.Core.Adapter import NativePartModel
from convert.adapters.solidworks.Core.Native import ParseKeywords
from interchange import FeatureStep, NativeFeatureDefinition
from interchange.Features.FeatureKinds import ChamferFeature, ShellFeature

# evidence archives remain separately pinned to the original native reopen receipts
KAssets = (
    Path(__file__).resolve().parents[4] / "re/solidworks/CatalogueEvidence/FinishOwners"
)


# public strict reads must preserve the recovered feature intent through interchange
def ReadFinish(Content: bytes) -> FeatureStep:
    Result = OpenDocument(
        Content,
        source_format="solidworks.sldprt",
        strict=True,
        include_brep=False,
        include_tessellation=False,
    )
    (StepValue,) = tuple(
        Entry for Entry in Result.feature_timeline if Entry.name == "RecipeFeature"
    )
    assert "end_condition" not in StepValue.attributes
    assert "direction_multiplier" not in StepValue.attributes
    assert StepValue.attributes["native_selection_references"]
    return StepValue


# retained vendor archives prevent synthetic dimension records from validating themselves
def ReadAsset(FileName: str) -> tuple[bytes, float, float | None]:
    Receipts = LoadJson((KAssets / "Evidence.json").read_bytes())
    (Receipt,) = tuple(Entry for Entry in Receipts if Entry["file"] == FileName)
    Content = (KAssets / FileName).read_bytes()
    assert HashBytes(Content).hexdigest() == Receipt["sha256"]
    return Content, float(Receipt["value_mm"]), Receipt["angle_degrees"]


# independent millimetre readings must survive display rounding and the saved driving edit
@Pytest.mark.parametrize(
    "FileName",
    (
        "ChamferMetric.SLDPRT",
        "ChamferEdit.SLDPRT",
        "ShellMetric.SLDPRT",
        "ShellEdit.SLDPRT",
    ),
)
def TestFinishRead(FileName: str) -> None:
    Source, ValueMm, AngleDeg = ReadAsset(FileName)
    StepValue = ReadFinish(Source)
    Definition = StepValue.definition
    if AngleDeg is None:
        assert isinstance(Definition, ShellFeature)
        assert Definition.thickness.value == Pytest.approx(ValueMm, abs=1e-12)
        assert StepValue.attributes["thickness_mm"] == Pytest.approx(ValueMm, abs=1e-12)
    else:
        assert isinstance(Definition, ChamferFeature)
        assert Definition.distance.value == Pytest.approx(ValueMm, abs=1e-12)
        assert Definition.mode == "distance_angle"
        assert Definition.angle is not None
        assert Definition.angle.value == Pytest.approx(AngleDeg, abs=1e-12)
        assert StepValue.attributes["distance_mm"] == Pytest.approx(ValueMm, abs=1e-12)


# changing one saved copy exercises disagreement through the real part container and strict sdk
def CorruptFinish(Content: bytes, FieldName: str, Delta: int) -> bytes:
    Archive = SldprtArchive.from_bytes(Content)
    Model = NativePartModel(Archive, None)
    (Feature,) = tuple(
        Entry for Entry in Model.features if Entry.name == "RecipeFeature"
    )
    StreamName = Feature.native_stream
    Resolved = bytearray(Archive.require(StreamName))
    (Dimension,) = tuple(
        Entry for Entry in Feature.dimensions if Entry.name == FieldName
    )
    assert Dimension.native_offset is not None
    PackInto("<d", Resolved, Dimension.native_offset + Delta, 0.125)
    Streams = {**Archive.streams, StreamName: bytes(Resolved)}
    return BuildSldprt(Streams, Template=Content)


# conflicting lengths and a lost angular scalar must retain native feature evidence
@Pytest.mark.parametrize(
    ("FileName", "FieldName", "Delta"),
    (
        ("ShellMetric.SLDPRT", "D1", 56),
        ("ChamferMetric.SLDPRT", "D1", 584),
        ("ChamferMetric.SLDPRT", "D2", 0),
    ),
)
def TestFinishGuard(FileName: str, FieldName: str, Delta: int) -> None:
    Source, _, _ = ReadAsset(FileName)
    StepValue = ReadFinish(CorruptFinish(Source, FieldName, Delta))
    assert isinstance(StepValue.definition, NativeFeatureDefinition)
    assert StepValue.definition.object_data["record_data"]


# retain angular intent even when the binary scalar path cannot corroborate the keyword dimension
def TestDegreeText() -> None:
    Source, _, Angle = ReadAsset("ChamferMetric.SLDPRT")
    Archive = SldprtArchive.from_bytes(Source)
    _, Features = ParseKeywords(Archive.require(KeywordStream))
    (Keyword,) = tuple(Entry for Entry in Features if Entry.name == "RecipeFeature")
    (Dimension,) = tuple(Entry for Entry in Keyword.dimensions if Entry.name == "D2")
    assert Dimension.source_text.endswith("\u00b0")
    assert Dimension.kind == "angle"
    assert Dimension.value_mm == Angle
