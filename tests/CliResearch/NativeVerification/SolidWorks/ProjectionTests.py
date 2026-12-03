from copy import deepcopy as CopyValue
from json import loads as DecodeJson
from pathlib import Path as FilePath

from pytest import mark as TestMark

from tests.CliResearch.NativeVerification.SolidWorks.CompareSolid import CompareSolid
from tests.CliResearch.NativeVerification.SolidWorks.SourceDocument import (
    SourceDocument,
)


# recorded licensed observations expose representation differences that authored observation fixtures missed
@TestMark.parametrize(
    "SourceName",
    ("Rectangle", "Polygon", "SavedWidth", "SavedHeight", "SavedDepth", "SavedPolygon"),
)
def CheckProjection(TmpPath: FilePath, SourceName: str) -> None:
    DocumentPath = SourceDocument(TmpPath, SourceName)
    Evidence = DecodeJson(
        FilePath(__file__).with_name(SourceName + ".json").read_bytes()
    )
    Result = CompareSolid(TmpPath, DocumentPath, Evidence)
    assert Result.returncode == 0, Result.stderr or Result.stdout
    Report = DecodeJson((TmpPath / "Compared.json").read_bytes())
    assert Report["full_semantics_verified"] is True
    assert Report["semantic_gaps"] == []
    assert Report["scope"] == "offline_measurement_comparison"
    assert Report["native_acceptance"] is Report["live_batch_verified"] is False


# operational tree normalization must preserve authored features datums order and suppression
@TestMark.parametrize(
    "DamageName", ("missing_feature", "extra_feature", "plane", "suppression")
)
def CheckTreeDamage(TmpPath: FilePath, DamageName: str) -> None:
    DocumentPath = SourceDocument(TmpPath, "Rectangle")
    Evidence = DecodeJson(FilePath(__file__).with_name("Rectangle.json").read_bytes())
    Features = Evidence["features"]
    if DamageName == "missing_feature":
        Features.pop()
    elif DamageName == "extra_feature":
        Features.append(
            {"name": "UnexpectedFillet", "type": "Fillet", "suppressed": False}
        )
    elif DamageName == "plane":
        Features[:] = [Value for Value in Features if Value["name"] != "Front Plane"]
    else:
        Features[-1]["suppressed"] = True
    Result = CompareSolid(TmpPath, DocumentPath, Evidence)
    assert Result.returncode == 5, Result.stderr or Result.stdout
    Report = DecodeJson((TmpPath / "Compared.json").read_bytes())
    assert Report["full_semantics_verified"] is False
    assert Report["native_acceptance"] is Report["live_batch_verified"] is False


# representation normalization must still reject broken bindings constraints and ambiguous point identity
@TestMark.parametrize(
    "DamageName",
    ("direction", "binding", "constraint", "operand", "point", "duplicate", "support"),
)
def CheckSketchBad(TmpPath: FilePath, DamageName: str) -> None:
    DocumentPath = SourceDocument(TmpPath, "Rectangle")
    Evidence = DecodeJson(FilePath(__file__).with_name("Rectangle.json").read_bytes())
    SketchValue = Evidence["semantics"]["sketches"][0]
    if DamageName == "direction":
        Evidence["semantics"]["features"][-1]["direction"] = [0, 0, -1]
    elif DamageName == "binding":
        Evidence["semantics"]["features"][-1]["bindings"][
            "length"
        ] = "width_mm@RectangleSketch"
    elif DamageName == "constraint":
        SketchValue["constraints"].pop()
    elif DamageName == "operand":
        SketchValue["constraints"][0]["operands"].reverse()
    elif DamageName == "point":
        SketchValue["entities"].pop()
    elif DamageName == "duplicate":
        SketchValue["entities"].append(CopyValue(SketchValue["entities"][-1]))
    else:
        SketchValue["support"]["normal"] = [1, 0, 0]
    Result = CompareSolid(TmpPath, DocumentPath, Evidence)
    assert Result.returncode == 5, Result.stderr or Result.stdout
    Report = DecodeJson((TmpPath / "Compared.json").read_bytes())
    assert Report["full_semantics_verified"] is False
    assert Report["native_acceptance"] is Report["live_batch_verified"] is False
