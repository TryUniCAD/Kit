from hashlib import sha256 as HashBytes
from pathlib import Path as FilePath
from typing import cast as CastValue

from pytest import mark as TestMarks

from convert.Formats.Fusion.ContainerCodec.ReadIndexed import ReadIndexed
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.DocumentCodec.Records.EmitDocSegment import EmitDocSegment
from tests.Convert.Formats.FusionCodec.Entities.ApiNativeTruth import ReadApiTruth


# native archives exercise unicode and repeated owner keys across the complete document reader
@TestMarks.parametrize(
    "FileName",
    (
        "00-empty.f3d",
        "01-ascii.f3d",
        "02-unicode.f3d",
        "03-empty-value.f3d",
        "04-two-names.f3d",
        "05-two-groups.f3d",
        "06-delete.f3d",
        "07-component.f3d",
        "08-body.f3d",
        "09-feature.f3d",
        "10-mixed-owners.f3d",
        "11-mixed-delete-all.f3d",
        "12-independent-unicode.f3d",
        "13-independent-repeated-key.f3d",
        "14-component-two-groups.f3d",
    ),
)
def TestApiArchive(FileName: str) -> None:
    Source = (
        FilePath(__file__).resolve().parents[5]
        / "re/CadCampaign20261204/FusionAttributes/Corpus"
        / FileName
    )
    Payload = Source.read_bytes()
    ExpectedHash, ExpectedValues = ReadApiTruth(FileName)
    assert HashBytes(Payload).hexdigest() == ExpectedHash
    ModelValue = ReadDocument(Payload)
    Container = ReadIndexed(Payload)[0]
    ApiGuids = {
        "8D1CF8AB-CC88-4CBA-957B-CE70ED893F1E",
        "D77FB9D4-4981-418D-B38D-42D1EB0A804A",
        "D77FB9D3-4981-418D-B38D-42D1EB0A804A",
        "10A0C147-A5CF-4EE0-98A4-CAB6DE438138",
        "9B42FB65-459B-4A8C-B1C1-C1C824450C79",
        "D77FB9D2-4981-418D-B38D-42D1EB0A804A",
        "D77FB9D5-4981-418D-B38D-42D1EB0A804A",
    }
    ActualValues: list[tuple[str, str, str]] = []
    for Segment, Original in zip(ModelValue.Segments, Container.Streams, strict=True):
        Rebuilt = EmitDocSegment(Segment)
        assert Rebuilt.Metadata == Original.Metadata
        assert Rebuilt.BulkData == Original.BulkData
        for Record in Segment.Records:
            if Record.Groups[0].ClassGuid in ApiGuids:
                assert all(Group.Opaque is None for Group in Record.Groups)
            if Record.Groups[0].ClassGuid != "D77FB9D2-4981-418D-B38D-42D1EB0A804A":
                continue
            assert all(Group.Opaque is None for Group in Record.Groups)
            Values = {
                Field.FieldName: Field.Value
                for Group in Record.Groups
                for Field in Group.Fields
            }
            assert all(
                isinstance(Values[FieldName], str)
                for FieldName in ("group", "name", "value")
            )
            ActualValues.append(
                (
                    CastValue(str, Values["group"]),
                    CastValue(str, Values["name"]),
                    CastValue(str, Values["value"]),
                )
            )
    assert tuple(sorted(ActualValues)) == ExpectedValues
