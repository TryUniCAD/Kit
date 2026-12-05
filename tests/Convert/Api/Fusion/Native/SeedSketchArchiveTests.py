from hashlib import sha256 as HashBytes
from json import loads as ParseJson
from pathlib import Path as FilePath

from pytest import mark as MarkTests

from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.DocumentRead import ReadFusionDoc
from interchange.document.Models.DocumentModel import CadDocument


# real authored feature archives expose seed state without replacing missing whole feature qualification
@MarkTests.parametrize(
    "FileName",
    (
        "ChamferBaseline.f3d",
        "ChamferDistanceDistanceEditDistanceXMm.f3d",
        "ChamferDistanceDistanceEditDistanceYMm.f3d",
        "HoleBaseline.f3d",
        "HoleSimpleEditDiameterMm.f3d",
        "HoleSimpleEditHoleDepthMm.f3d",
        "MirrorBodyBaseline.f3d",
        "MirrorBodyEditSeedWidthMm.f3d",
        "MoveBodyBaseline.f3d",
        "MoveBodyEditDxMm.f3d",
        "OffsetFaceBaseline.f3d",
        "OffsetFaceEditDistanceMm.f3d",
        "PatternCircularBaseline.f3d",
        "PatternCircularEditCount.f3d",
        "PatternLinearBaseline.f3d",
        "PatternLinearEditCount.f3d",
        "ScaleBodyBaseline.f3d",
        "ScaleBodyEditScaleFactor.f3d",
    ),
)
def TestSeedArchive(FileName: str) -> None:
    RootPath = FilePath(__file__).resolve().parents[5]
    ScopePath = RootPath / "re/CadCampaign20261204/FusionSeedSemantics/InputScope.json"
    assert HashBytes(ScopePath.read_bytes()).hexdigest() == (
        "ebb6da6036088b398d527e538ac74cdc55f9e1981f17be060e30ad8d5e2e2d29"
    )
    CaseValue = next(
        Value
        for Value in ParseJson(ScopePath.read_text())["inputs"]
        if FilePath(Value["path"]).name == FileName
    )
    Payload = (RootPath / CaseValue["path"]).read_bytes()
    assert HashBytes(Payload).hexdigest() == CaseValue["sha256"]
    Segment = next(
        Value
        for Value in ReadDocument(Payload).Segments
        if Value.Metadata.Header.SegmentId == 0
    )
    NativeFields = {
        Record.ObjectId: {
            Field.FieldName: Field.Value
            for Value in Segment.Records
            if Value.ObjectId == Record.ObjectId
            for Group in Value.Groups
            for Field in Group.Fields
        }
        for Record in Segment.Records
        if Record.IsPrimary
    }
    Document = ReadFusionDoc(Payload)
    SketchValue = next(
        Value for Value in Document.sketches if Value.name == "SeedProfile"
    )
    NativeSketch = CaseValue["native_observation"]["seed_sketch"]
    assert len(SketchValue.entities) == NativeSketch["point_count"] + len(
        NativeSketch["curves"]
    )
    assert len(SketchValue.constraints) == len(NativeSketch["constraints"]) + len(
        NativeSketch["dimensions"]
    )
    assert not any(
        Value.kind in ("horizontal", "vertical") for Value in SketchValue.constraints
    )
    for Entity in SketchValue.entities:
        assert Entity.provenance is not None
        Native = NativeFields[int(Entity.provenance.native_id)]
        assert (
            Entity.attributes["fusion.native_is_fully_constrained"]
            is Native["isFullyConstrained"]
        )
        assert Entity.fixed is Native["isFixed"]
        if "isOrigin" in Native:
            assert Entity.construction is Native["isOrigin"]
    Drivers = {
        Value.id: Value
        for Value in Document.parameters
        if Value.id in SketchValue.parameter_ids
    }
    for Dimension in NativeSketch["dimensions"]:
        Driver = next(
            Value for Value in Drivers.values() if Value.name == Dimension["parameter"]
        )
        Matches = tuple(
            Value
            for Value in SketchValue.constraints
            if Value.parameter_id == Driver.id
        )
        assert len(Matches) == 1 and Matches[0].driving is Dimension["driving"]
    assert SketchValue.attributes["fusion.geometry_partial"] is False
    assert CadDocument.from_json(Document.to_json()) == Document
