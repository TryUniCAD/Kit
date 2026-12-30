from pathlib import Path as FilePath
from json import dumps as EncodeJson, loads as DecodeJson

from pytest import mark as TestMark

from interchange.document.Models.DocumentModel import CadDocument

from tests.CliResearch.CheckReceipt import CheckReceipt
from tests.CliResearch.DirectReader import DirectReader
from tests.CliResearch.ResearchAssets import KSwAsset
from tests.CliResearch.ResearchClient import ResearchCli
from tests.CliResearch.ResearchRoot import ResearchRoot
from tests.CliResearch.Assembly.LinkProof import CheckAsmProof
from tests.Convert.Commands.CliProcess import CliProcess

# the reserved part exercises pinned batch paths with embedded spaces
KHoldoutAsset = (
    "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/"
    "CUBIERTA.SLDPRT"
)


# solidworks dispatch must preserve reader receipts and refuse overwriting existing artifacts
def CheckSwReceipts(TmpPath: FilePath) -> None:
    Direct = TmpPath / "Direct"
    Bridged = TmpPath / "Bridged"
    Arguments = ("--asset", KSwAsset)
    Reference = DirectReader(
        TmpPath, "SolidworksReader.py", *Arguments, "--output", str(Direct)
    )
    Result = ResearchCli(TmpPath, "solidworks", *Arguments, "--output", str(Bridged))
    assert Reference.returncode == 0 and Result.returncode == 4, (
        Reference.stderr,
        Result.stderr,
    )
    assert {Value.name for Value in Direct.iterdir()} == {
        "document.json",
        "receipt.json",
    }
    assert {Value.name for Value in Bridged.iterdir()} == {
        "document.json",
        "receipt.json",
        "NativeVerification.json",
    }
    NativeReport = DecodeJson((Bridged / "NativeVerification.json").read_bytes())
    assert NativeReport["status"] == "api_unavailable"
    assert NativeReport["action"]
    assert NativeReport["portable_complete"] is False
    assert NativeReport["conversion_qualified"] is False
    assert NativeReport["full_semantics_verified"] is False
    assert "constraint_operands" in NativeReport["semantic_gaps"]
    for FileName in ("document.json", "receipt.json"):
        assert (Direct / FileName).read_bytes() == (Bridged / FileName).read_bytes()
    CheckReceipt(Bridged)
    Before = {Value.name: Value.read_bytes() for Value in Bridged.iterdir()}
    Repeated = ResearchCli(TmpPath, "solidworks", *Arguments, "--output", str(Bridged))
    assert Repeated.returncode == 1
    assert {Value.name: Value.read_bytes() for Value in Bridged.iterdir()} == Before


# callers need ordered batch evidence with the same bytes as singleton decoding
def CheckSwBatch(TmpPath: FilePath) -> None:
    Batch = TmpPath / "Batch"
    Arguments = ("--batch", "--asset", KHoldoutAsset, "--asset", KSwAsset)
    Result = ResearchCli(TmpPath, "solidworks", *Arguments, "--output", str(Batch))
    assert Result.returncode == 4, Result.stderr
    Summary = DecodeJson((Batch / "summary.json").read_bytes())
    assert DecodeJson(Result.stdout)["assets"] == Summary["assets"]
    assert [Entry["path"] for Entry in Summary["assets"]] == [KHoldoutAsset, KSwAsset]
    assert DecodeJson((Batch / "NativeVerification.json").read_bytes())["status"] == (
        "api_unavailable"
    )
    for Index, Entry in enumerate(Summary["assets"]):
        Single = TmpPath / f"Single{Index}"
        Reply = DirectReader(
            TmpPath,
            "SolidworksReader.py",
            "--asset",
            Entry["path"],
            "--output",
            str(Single),
        )
        assert Reply.returncode == 0, Reply.stderr
        assert DecodeJson(Reply.stdout)["fingerprint"] == Entry["fingerprint"]
        for FileName in ("document.json", "receipt.json"):
            assert (Batch / Entry["directory"] / FileName).read_bytes() == (
                Single / FileName
            ).read_bytes()


# a failed second pin must never expose the first staged document
def CheckSwBatchPin(TmpPath: FilePath) -> None:
    Manifest = DecodeJson((ResearchRoot() / "re/automation/Corpus.json").read_bytes())
    for Asset in Manifest["assets"]:
        if Asset["path"] == KSwAsset:
            Asset["sha256"] = "0" * 64
    ManifestPath = TmpPath / "Manifest.json"
    _ = ManifestPath.write_text(EncodeJson(Manifest), encoding="utf-8")
    Batch = TmpPath / "Batch"
    Result = ResearchCli(
        TmpPath,
        "solidworks",
        "--batch",
        "--asset",
        KHoldoutAsset,
        "--asset",
        KSwAsset,
        "--manifest",
        str(ManifestPath),
        "--output",
        str(Batch),
    )
    assert Result.returncode == 1, Result.stderr
    assert "asset bytes differ from the pinned digest/prefix" in Result.stderr
    assert not Batch.exists()
    assert not list(TmpPath.glob(".reader-*"))


# separate private staging roots must preserve assembly evidence across reader invocations
@TestMark.parametrize(
    "FileName,MateCount",
    (
        ("ENSAMBLAJE DE SEGURO DE ARBOL DE LEVAS.SLDASM", 3),
        ("Cylinder Head Assy 1.SLDASM", 240),
    ),
)
def CheckAssembly(TmpPath: FilePath, FileName: str, MateCount: int) -> None:
    Asset = (
        "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/"
        + FileName
    )
    First = TmpPath / "First"
    Second = TmpPath / "Réplica[2]+" / "Second"
    for Target in (First, Second):
        Result = DirectReader(
            TmpPath, "SolidworksReader.py", "--asset", Asset, "--output", str(Target)
        )
        assert Result.returncode == 0, Result.stderr
    for FileName in ("document.json", "receipt.json"):
        assert (First / FileName).read_bytes() == (Second / FileName).read_bytes()
    Receipt = DecodeJson((First / "receipt.json").read_bytes())
    assert Receipt["assembly_counts"]["mates"] == MateCount
    CheckAsmProof(First)
    Target = TmpPath / "Blocked.json"
    Rejected = CliProcess(
        TmpPath, "convert", str(First / "document.json"), str(Target), "--json"
    )
    assert Rejected.returncode == 1 and not Target.exists()
    assert "UnqualifiedResearch" in Rejected.stderr


# corrupt component pins must fail before an otherwise readable assembly becomes visible
@TestMark.parametrize("FieldName,FieldValue", (("sha256", "0" * 64), ("size_bytes", 1)))
def CheckLinkPins(TmpPath: FilePath, FieldName: str, FieldValue: str | int) -> None:
    Manifest = DecodeJson((ResearchRoot() / "re/automation/Corpus.json").read_bytes())
    Asset = (
        "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/"
        "ENSAMBLAJE DE SEGURO DE ARBOL DE LEVAS.SLDASM"
    )
    for Entry in Manifest["assets"]:
        if Entry["path"].endswith("/CUBIERTA DE SOPORTE DE ARBOL DE LEVAS.SLDPRT"):
            Entry[FieldName] = FieldValue
    ManifestPath = TmpPath / "Manifest.json"
    _ = ManifestPath.write_text(EncodeJson(Manifest), encoding="utf-8")
    Target = TmpPath / "Rejected"
    Result = DirectReader(
        TmpPath,
        "SolidworksReader.py",
        "--asset",
        Asset,
        "--manifest",
        str(ManifestPath),
        "--output",
        str(Target),
    )
    assert Result.returncode == 1 and not Target.exists()
    assert not list(TmpPath.glob(".reader-*"))


# cached meshes must not turn a missing pinned component into a resolved source
def CheckLostLink(TmpPath: FilePath) -> None:
    Manifest = DecodeJson((ResearchRoot() / "re/automation/Corpus.json").read_bytes())
    Manifest["assets"] = [
        Entry
        for Entry in Manifest["assets"]
        if not Entry["path"].endswith("/CUBIERTA DE SOPORTE DE ARBOL DE LEVAS.SLDPRT")
    ]
    ManifestPath = TmpPath / "Manifest.json"
    _ = ManifestPath.write_text(EncodeJson(Manifest), encoding="utf-8")
    Asset = (
        "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/"
        "ENSAMBLAJE DE SEGURO DE ARBOL DE LEVAS.SLDASM"
    )
    Target = TmpPath / "Missing"
    Result = DirectReader(
        TmpPath,
        "SolidworksReader.py",
        "--asset",
        Asset,
        "--manifest",
        str(ManifestPath),
        "--output",
        str(Target),
    )
    assert Result.returncode == 0, Result.stderr
    Document = CadDocument.from_json(
        (Target / "document.json").read_text(encoding="utf-8")
    )
    assert Document.assembly is not None
    Missing = next(
        Entry
        for Entry in Document.assembly.definitions
        if Entry.name == "CUBIERTA DE SOPORTE DE ARBOL DE LEVAS"
    )
    assert Missing.attributes["source_resolved"] is False
    assert not Missing.document_id and Missing.mesh_ids
    CheckAsmProof(Target)


# real nested assemblies must expose pinned part links while retaining unresolved native scope
def CheckNestedLink(TmpPath: FilePath) -> None:
    Asset = (
        "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/"
        "Engine Assy KF EDIT 2.SLDASM"
    )
    Target = TmpPath / "Nested"
    Result = DirectReader(
        TmpPath, "SolidworksReader.py", "--asset", Asset, "--output", str(Target)
    )
    assert Result.returncode == 0, Result.stderr
    Receipt = DecodeJson((Target / "receipt.json").read_bytes())
    assert Receipt["assembly_counts"]["documents"] == 61
    assert Receipt["assembly_counts"]["mates"] == 772
    Linked = Receipt["linked_sources"]
    assert (
        sum(Entry["source"]["format_id"] == "solidworks.sldasm" for Entry in Linked)
        == 4
    )
    assert (
        sum(Entry["source"]["format_id"] == "solidworks.sldprt" for Entry in Linked)
        == 57
    )
    SourcePins = {
        Entry["path"]: Entry["sha256"] for Entry in Receipt["assembly_sources"]
    }
    assert len({Entry["source"]["path"] for Entry in Linked}) == 61
    assert all(
        SourcePins[Entry["source"]["path"]] == Entry["source"]["sha256"]
        for Entry in Linked
    )
    assert Receipt["portable_complete"] is False


# equal radii and overlapping point handles require slot specific diameter references
def ReadDiameters(TmpPath: FilePath) -> FilePath:
    Asset = (
        "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/"
        "MULTIPLE DE ESCAPE.SLDPRT"
    )
    Target = TmpPath / "DiameterSlots"
    Result = DirectReader(
        TmpPath, "SolidworksReader.py", "--asset", Asset, "--output", str(Target)
    )
    assert Result.returncode == 0, Result.stderr
    return Target


# duplicate dimensions must stay attached to their own circle and centerline
def CheckDiameters(TmpPath: FilePath) -> None:
    Target = ReadDiameters(TmpPath)
    Document = DecodeJson((Target / "document.json").read_bytes())
    Sketch = next(
        EntryValue
        for EntryValue in Document["sketches"]["$tuple"]
        if EntryValue["attributes"]["native_object_id"] == 133
    )
    Circles = [
        Entity
        for Entity in Sketch["entities"]["$tuple"]
        if Entity["geometry"]["$type"] == "CircleGeometry"
    ]
    assert len(Circles) == 8
    Rules = {
        EntryValue["id"]: EntryValue for EntryValue in Sketch["constraints"]["$tuple"]
    }
    for SlotIndex, Circle in enumerate(Circles):
        RuleItem = Rules[f"sldprt:constraint:133:dimension:D{2 * (SlotIndex + 1)}"]
        assert RuleItem["kind"] == "diameter"
        assert RuleItem["attributes"]["native_references"]["$tuple"] == [
            f"native:8102:{SlotIndex}"
        ]
        assert Circle["attributes"]["object_index"] == SlotIndex + 1
        assert abs(Circle["geometry"]["radius"] * 2 - 6) < 1e-9
        assert [
            ReferenceItem["entity_id"]
            for ReferenceItem in RuleItem["references"]["$tuple"]
        ] == [Circle["id"]]
        Distance = Rules[f"sldprt:constraint:133:dimension:D{2 * SlotIndex + 3}"]
        assert Distance["kind"] == "distance"
        First, Second = Distance["references"]["$tuple"]
        assert First["entity_id"] == Circle["id"] and First["point"] == "center"
        LineItem = next(
            Entity
            for Entity in Sketch["entities"]["$tuple"]
            if Entity["id"] == Second["entity_id"]
        )
        assert Second["point"] == "" and LineItem["geometry"]["$type"] == "LineGeometry"
        assert LineItem["attributes"]["object_index"] == SlotIndex + 3
        assert Distance["attributes"]["native_value"] == 10.0
    GapRule = Rules["sldprt:constraint:133:dimension:D1"]
    assert GapRule["kind"] == "distance"
    assert GapRule["attributes"]["native_value"] == 15.0
    Lines = [
        Entity
        for Entity in Sketch["entities"]["$tuple"]
        if Entity["geometry"]["$type"] == "LineGeometry"
    ]
    assert [
        ReferenceItem["entity_id"] for ReferenceItem in GapRule["references"]["$tuple"]
    ] == [LineValue["id"] for LineValue in Lines[:2]]
    for EndIndex in ("start", "end"):
        assert (
            Lines[1]["geometry"][EndIndex]["y"] - Lines[0]["geometry"][EndIndex]["y"]
            == 15.0
        )
    assert (
        DecodeJson((Target / "receipt.json").read_bytes())["portable_complete"] is False
    )


# creation records must identify the same producer through the pinned reader process
def CheckAxisHeader(TmpPath: FilePath) -> None:
    Folder = "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/"
    Target = TmpPath / "AxisHeader"
    Result = DirectReader(
        TmpPath,
        "SolidworksReader.py",
        "--asset",
        Folder + "CUIETA DE ENTRADA DE GASES.SLDPRT",
        "--output",
        str(Target),
    )
    assert Result.returncode == 0, Result.stderr
    Document = DecodeJson((Target / "document.json").read_bytes())
    AxisAttrs = {
        Entity["attributes"]["axis_reference_offset"]: Entity["attributes"]
        for Sketch in Document["sketches"]["$tuple"]
        for Entity in Sketch["entities"]["$tuple"]
        if "axis_reference_offset" in Entity["attributes"]
    }
    assert set(AxisAttrs) == {385467, 599515}
    assert AxisAttrs[385467]["axis_source_offset"] == 244419
    Creation = AxisAttrs[599515]
    assert Creation["axis_source_feature_id"] == 875
    assert Creation["axis_file_reference"] == 69
    assert Creation["axis_time_word"] == 1547307194
    assert Creation["axis_source_stream"] == "Contents/Config-0-ModelHeader"
    assert Creation["axis_source_offset"] == 6442


# directed sketch rays must preserve operand order and angular parameter units
def CheckLineAngle(TmpPath: FilePath) -> None:
    Asset = (
        "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/"
        "SOMBRERETE DE BIELA.SLDPRT"
    )
    Target = TmpPath / "LineAngle"
    Result = DirectReader(
        TmpPath, "SolidworksReader.py", "--asset", Asset, "--output", str(Target)
    )
    assert Result.returncode == 0, Result.stderr
    Document = DecodeJson((Target / "document.json").read_bytes())
    Sketch = next(
        EntryValue
        for EntryValue in Document["sketches"]["$tuple"]
        if EntryValue["attributes"]["native_object_id"] == 38
    )
    RuleItem = next(
        EntryValue
        for EntryValue in Sketch["constraints"]["$tuple"]
        if EntryValue["id"] == "sldprt:constraint:38:dimension:D3"
    )
    assert RuleItem["kind"] == "angle" and RuleItem["driving"]
    Lines = {
        EntryValue["id"]: EntryValue
        for EntryValue in Sketch["entities"]["$tuple"]
        if EntryValue["geometry"]["$type"] == "LineGeometry"
    }
    assert [
        Lines[ReferenceItem["entity_id"]]["attributes"]["object_index"]
        for ReferenceItem in RuleItem["references"]["$tuple"]
    ] == [9, 10]
    Second = next(
        EntryValue
        for EntryValue in Sketch["constraints"]["$tuple"]
        if EntryValue["id"] == "sldprt:constraint:38:dimension:D4"
    )
    assert Second["kind"] == "angle" and Second["driving"]
    FirstRay, SecondRay = (
        Lines[ReferenceItem["entity_id"]]["geometry"]
        for ReferenceItem in Second["references"]["$tuple"]
    )
    assert FirstRay["start"] == SecondRay["end"]
    assert round(FirstRay["end"]["y"], 6) == -61.9
    assert round(SecondRay["start"]["x"], 6) == -36
    assert all(
        "profile_index" not in LineItem["attributes"] for LineItem in Lines.values()
    )
    Parameter = next(
        EntryValue
        for EntryValue in Document["parameters"]["$tuple"]
        if EntryValue["id"] == RuleItem["parameter_id"]
    )
    assert Parameter["value"]["unit"] == "deg" and Parameter["value"]["value"] == 45.0
    assert Parameter["attributes"]["native_unit"] == "rad"
    assert (
        DecodeJson((Target / "receipt.json").read_bytes())["portable_complete"] is False
    )


# the native supplementary mode distinguishes a sixty degree corner from a 120 degree turn
def CheckSupplement(TmpPath: FilePath) -> None:
    Asset = (
        "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/"
        "TORNILLO CABEZA HEXAGONAL_RODAMIENTO.SLDPRT"
    )
    Target = TmpPath / "Corner"
    Result = DirectReader(
        TmpPath, "SolidworksReader.py", "--asset", Asset, "--output", str(Target)
    )
    assert Result.returncode == 0, Result.stderr
    Document = DecodeJson((Target / "document.json").read_bytes())
    RuleItem = next(
        EntryValue
        for Sketch in Document["sketches"]["$tuple"]
        for EntryValue in Sketch["constraints"]["$tuple"]
        if EntryValue["id"] == "sldprt:constraint:83:dimension:D1"
    )
    assert RuleItem["kind"] == "angle" and RuleItem["driving"]
    assert RuleItem["attributes"]["native_angle_mode"] == 3
    assert round(RuleItem["attributes"]["native_value"], 8) == 60
    assert [
        ReferenceItem["entity_id"] for ReferenceItem in RuleItem["references"]["$tuple"]
    ] == [
        "sldprt:sketch:83:native:46744",
        "sldprt:sketch:83:native:46652",
    ]
    assert (
        DecodeJson((Target / "receipt.json").read_bytes())["portable_complete"] is False
    )


# saved proxies keep their local coordinates and independently resolved configuration points
def CheckProxyPoint(TmpPath: FilePath) -> None:
    Asset = (
        "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/"
        "10MM x 20MM x 13MM head 316 Stainless Steel Socket Head Screw.SLDPRT"
    )
    Target = TmpPath / "Proxy"
    Result = DirectReader(
        TmpPath, "SolidworksReader.py", "--asset", Asset, "--output", str(Target)
    )
    assert Result.returncode == 0, Result.stderr
    Document = DecodeJson((Target / "document.json").read_bytes())
    Point = next(
        EntryValue
        for Sketch in Document["sketches"]["$tuple"]
        for EntryValue in Sketch["entities"]["$tuple"]
        if EntryValue["id"] == "sldprt:sketch:145:native:12992"
    )
    Origin = next(
        EntryValue["attributes"]
        for Sketch in Document["sketches"]["$tuple"]
        for EntryValue in Sketch["entities"]["$tuple"]
        if EntryValue["id"] == "sldprt:sketch:152:native:20820"
    )
    SecondPoint = next(
        Entity["attributes"]
        for Sketch in Document["sketches"]["$tuple"]
        for Entity in Sketch["entities"]["$tuple"]
        if Entity["id"] == "sldprt:sketch:225:native:30392"
    )
    assert (
        Origin["external_feature_id"] == 5
        and Origin["external_point_slot"] == 0
        and Origin["external_point_id"] == 1
    )
    for Attributes, PointSlot, Identity in (
        (Point["attributes"], 24, 25),
        (SecondPoint, 28, 32),
    ):
        assert Attributes["external_feature_id"] == 63
        assert Attributes["external_point_slot"] == PointSlot
        assert Attributes["external_point_id"] == Identity
    assert Point["geometry"]["$type"] == "PointGeometry"
    assert Point["geometry"]["point"]["y"] == 4.0
    assert Point["attributes"]["external_point_metres"]["$tuple"] == [0.0, 0.004]
    assert Point["attributes"]["record_data"]["$bytes"]
    assert (
        DecodeJson((Target / "receipt.json").read_bytes())["portable_complete"] is False
    )


# external handles use counted point slots even when the target object numbers differ
def CheckOwners(TmpPath: FilePath) -> None:
    Asset = (
        "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/"
        "CUIETA DE ENTRADA DE GASES.SLDPRT"
    )
    Target = TmpPath / "PointOwners"
    Result = DirectReader(
        TmpPath, "SolidworksReader.py", "--asset", Asset, "--output", str(Target)
    )
    assert Result.returncode == 0, Result.stderr
    Document = DecodeJson((Target / "document.json").read_bytes())
    Links = {
        EntryValue["id"]: (
            EntryValue["attributes"]["external_feature_id"],
            EntryValue["attributes"]["external_point_slot"],
            EntryValue["attributes"]["external_point_id"],
        )
        for Sketch in Document["sketches"]["$tuple"]
        for EntryValue in Sketch["entities"]["$tuple"]
        if "external_feature_id" in EntryValue["attributes"]
    }
    AxisData = next(
        EntryValue["attributes"]
        for Sketch in Document["sketches"]["$tuple"]
        for EntryValue in Sketch["entities"]["$tuple"]
        if EntryValue["id"] == "sldprt:sketch:666:native:385300"
    )
    assert AxisData["temporary_axis_direction"]["$tuple"] == [0.0, 0.0, 1.0]
    assert AxisData["temporary_axis_point_metres"]["$tuple"] == [
        0.004173916201017416,
        -0.05335,
        -0.03,
    ]
    assert AxisData["axis_source_feature_id"] == 367
    assert AxisData["axis_file_reference"] == 69
    assert AxisData["axis_time_word"] == 1547271054
    assert AxisData["axis_source_offset"] == 244419
    assert AxisData["axis_reference_offset"] == 385467
    assert "external_feature_id" not in AxisData
    assert Links["sldprt:sketch:1021:native:617466"] == (250, 4, 7)
    assert Links["sldprt:sketch:250:native:168994"] == (5, 0, 1)
    assert (
        DecodeJson((Target / "receipt.json").read_bytes())["portable_complete"] is False
    )


# the component class in a later temporary axis can differ from the inline declaration
def CheckAxisLayout(TmpPath: FilePath) -> None:
    Asset = (
        "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/"
        "Turbo Tube.SLDPRT"
    )
    Target = TmpPath / "AxisLayout"
    Result = DirectReader(
        TmpPath, "SolidworksReader.py", "--asset", Asset, "--output", str(Target)
    )
    assert Result.returncode == 0, Result.stderr
    Document = DecodeJson((Target / "document.json").read_bytes())
    AxisData = next(
        EntryValue["attributes"]
        for Sketch in Document["sketches"]["$tuple"]
        for EntryValue in Sketch["entities"]["$tuple"]
        if EntryValue["id"] == "sldprt:sketch:250:native:290561"
    )
    assert AxisData["axis_source_feature_id"] == 246
    assert AxisData["temporary_axis_direction"]["$tuple"] == [0.0, 0.0, 1.0]
    assert (
        AxisData["temporary_axis_point_metres"]["$tuple"][:2]
        == AxisData["external_point_metres"]["$tuple"]
    )
    assert (
        DecodeJson((Target / "receipt.json").read_bytes())["portable_complete"] is False
    )


# the declared component and three reused vertex tags must agree with the saved profile corners
def CheckVertices(TmpPath: FilePath) -> None:
    Asset = (
        "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/"
        "BIELA.SLDPRT"
    )
    Target = TmpPath / "Vertices"
    Result = DirectReader(
        TmpPath, "SolidworksReader.py", "--asset", Asset, "--output", str(Target)
    )
    assert Result.returncode == 0, Result.stderr
    Document = DecodeJson((Target / "document.json").read_bytes())
    Entities = {
        Entity["id"]: Entity
        for Sketch in Document["sketches"]["$tuple"]
        for Entity in Sketch["entities"]["$tuple"]
    }
    for Offset, XValue, YValue in (
        (81210, 36, 9),
        (82007, 36, -9),
        (82749, -36, -9),
        (83369, -36, 9),
    ):
        Entity = Entities[f"sldprt:sketch:196:native:{Offset}"]
        assert Entity["geometry"]["$type"] == "PointGeometry"
        Point = Entity["geometry"]["point"]
        assert abs(Point["x"] - XValue) < 1e-10
        assert abs(Point["y"] - YValue) < 1e-10
        assert Entity["attributes"]["record_data"]["$bytes"]
        assert "external_feature_id" not in Entity["attributes"]
    Receipt = DecodeJson((Target / "receipt.json").read_bytes())
    assert Receipt["portable_complete"] is False


# counted distance handles must retain their ordered closed profile edges
def CheckProfileGap(TmpPath: FilePath) -> None:
    Asset = (
        "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/"
        "BLOQUE V8.SLDPRT"
    )
    Target = TmpPath / "ProfileGap"
    Result = DirectReader(
        TmpPath, "SolidworksReader.py", "--asset", Asset, "--output", str(Target)
    )
    assert Result.returncode == 0, Result.stderr
    Document = DecodeJson((Target / "document.json").read_bytes())
    GapRule = next(
        Constraint
        for Sketch in Document["sketches"]["$tuple"]
        for Constraint in Sketch["constraints"]["$tuple"]
        if Constraint["id"] == "sldprt:constraint:605:dimension:D1"
    )
    assert GapRule["kind"] == "distance"
    assert GapRule["attributes"]["native_value"] == 100.0
    assert [RefValue["entity_id"] for RefValue in GapRule["references"]["$tuple"]] == [
        "sldprt:sketch:605:profile:0:edge:1",
        "sldprt:sketch:605:profile:0:edge:3",
    ]
