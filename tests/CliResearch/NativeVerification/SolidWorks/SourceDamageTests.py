from copy import deepcopy as CopyValue
from json import dumps as EncodeJson, loads as DecodeJson
from pathlib import Path as FilePath

from pytest import mark as TestMark

from tests.CliResearch.NativeVerification.SolidWorks.CompareSolid import CompareSolid
from tests.CliResearch.NativeVerification.SolidWorks.SourceDocument import (
    SourceDocument,
)


# serialized source corruption must survive normalization as a failed process comparison
@TestMark.parametrize(
    "DamageName",
    (
        "self_join",
        "suppressed_join",
        "bound_join",
        "reference_join",
        "false_alias",
        "wrong_alias",
        "marker_alias",
        "identity_alias",
        "unproved_master",
    ),
)
def CheckSourceBad(TmpPath: FilePath, DamageName: str) -> None:
    DocumentPath = SourceDocument(TmpPath, "Rectangle")
    Document = DecodeJson(DocumentPath.read_bytes())
    SketchValue = Document["sketches"]["$tuple"][0]
    if DamageName.endswith("join"):
        Relation = next(
            Value
            for Value in SketchValue["constraints"]["$tuple"]
            if Value["attributes"].get("inferred")
        )
        if DamageName == "self_join":
            Relation["references"]["$tuple"][1] = CopyValue(
                Relation["references"]["$tuple"][0]
            )
        elif DamageName == "suppressed_join":
            Relation["suppressed"] = True
        elif DamageName == "bound_join":
            Relation["parameter_id"] = Document["parameters"]["$tuple"][0]["id"]
        else:
            Relation["driving"] = False
    elif DamageName.endswith("alias"):
        PointValue = next(
            Value
            for Value in SketchValue["entities"]["$tuple"]
            if Value["id"].endswith(":native:6127")
        )
        if DamageName == "marker_alias":
            PointValue["attributes"]["object_index"] = 999
        else:
            PointValue["attributes"]["native_point_id"] = {
                "$tuple": [999 if DamageName == "false_alias" else 2, 999]
            }
        if DamageName in ("false_alias", "wrong_alias"):
            PointValue["provenance"] = None
    else:
        FeatureValue = CopyValue(Document["feature_timeline"]["$tuple"][0])
        FeatureValue.update(
            id="unproved-master",
            name="",
            order=max(
                Value["order"] for Value in Document["feature_timeline"]["$tuple"]
            )
            + 1,
            attributes={
                "native_type": "Sheet-Metal Master",
                "solidworks.empty_sheet_metal_master": True,
            },
            provenance=None,
        )
        FeatureValue["definition"]["object_data"][
            "native_class"
        ] = "moSheetMetalMaster_c"
        Document["feature_timeline"]["$tuple"].append(FeatureValue)
    RejectSource(TmpPath, DocumentPath, Document)


# the installed comparison process must reject serialized source mutations
def RejectSource(
    TmpPath: FilePath, DocumentPath: FilePath, Document: dict[str, object]
) -> None:
    _ = DocumentPath.write_text(EncodeJson(Document), encoding="utf-8")
    Evidence = DecodeJson(FilePath(__file__).with_name("Rectangle.json").read_bytes())
    Result = CompareSolid(TmpPath, DocumentPath, Evidence)
    assert Result.returncode == 5, Result.stderr or Result.stdout
    Report = DecodeJson((TmpPath / "Compared.json").read_bytes())
    assert Report["full_semantics_verified"] is False


# authored native folders must remain observable even when empty and suppressed
def CheckFolder(TmpPath: FilePath) -> None:
    DocumentPath = SourceDocument(TmpPath, "Rectangle")
    Evidence = DecodeJson(FilePath(__file__).with_name("Rectangle.json").read_bytes())
    Evidence["features"].append(
        {"name": "AuthoredFolder", "type": "FtrFolder", "suppressed": True}
    )
    Result = CompareSolid(TmpPath, DocumentPath, Evidence)
    assert Result.returncode == 5, Result.stderr or Result.stdout
    Report = DecodeJson((TmpPath / "Compared.json").read_bytes())
    assert Report["full_semantics_verified"] is False
