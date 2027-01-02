from json import loads as LoadJson
from math import radians as ToRadians

from pytest import approx as Approx, mark as MarkTests

from convert.Commands.Qualified.ProjectPartJson import (
    KPartEpoch,
    KPartLocator,
    KPartSizes,
)
from convert.api.EditPartSizes import EditPartSizes
from interchange.Enums.EnumValues import ParameterRole, ValueKind
from interchange.Features.FeatureAngleRev import AngularRevolve
from interchange.Records.RecordTopology import TopologyCounts
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.PartConversion.Preview.ReadPreview import ReadPreview
from tests.Convert.Solidworks.RevolveAngles.ReadAngleCase import ReadAngleCase
from tests.Convert.Solidworks.SharedRevolve.ReadRevCase import (
    KRevolvePins,
    KRevolveProof,
)


# editable json needs the original identity and actual angular driver without stale solid measurements or embedded archives
def RestoreAngle(
    Original: CadDocument, Edited: CadDocument, Radians: float
) -> CadDocument:
    Serialized = Edited.to_json()
    assert (
        "$bytes" not in Serialized and "solidworks_source_bytes" not in Edited.metadata
    )
    Restored = CadDocument.from_json(Serialized)
    assert Restored == Edited and Restored.brep is None and not Restored.brep_payloads
    assert Restored.source.sha256 == Original.source.sha256
    assert Restored.source.path == Original.source.path
    assert Restored.source.container_version == Original.source.container_version
    assert {KPartEpoch, KPartLocator, KPartSizes} <= Restored.metadata.keys()
    (Driver,) = Restored.parameters
    (Initial,) = Original.parameters
    assert Restored.metadata[KPartSizes] == {Initial.id: Initial.value.value}
    assert Driver.id == Initial.id and Driver.role == ParameterRole.KDriving
    assert Driver.value.kind == ValueKind.KAngle and Driver.value.unit == "rad"
    assert Driver.value.value == Radians
    (Feature,) = Restored.feature_timeline
    assert isinstance(Feature.definition, AngularRevolve)
    (OriginalAxis,) = (
        Entry.definition
        for Entry in Original.feature_timeline
        if isinstance(Entry.definition, AngularRevolve)
    )
    assert Feature.definition == OriginalAxis
    assert (
        Feature.id == Driver.owner_id
        and Feature.definition.AlongParameterId == Driver.id
    )
    (Solid,) = Restored.bodies
    assert Solid.topology == TopologyCounts()
    assert "solidworks.body_centroid_mm" not in Solid.attributes
    return Restored


# the centroid distinguishes the reversed sweep while area and volume independently measure angular extent
def VerifyRevEdit(Document: CadDocument, Plane: str, Phases: tuple[str, ...]) -> None:
    Preview = ReadPreview(Document)
    (Solid,) = Preview.Bodies
    assert len(Preview.Model.faces) == Solid.topology.face_count == 6
    NativePath = KRevolveProof / "SdkPrincipalRevolveMacNative01.json"
    Report = LoadJson(NativePath.read_bytes())
    assert Report["controls_healthy"] is True
    (Record,) = (
        Entry
        for Entry in Report["cases"].values()
        if Entry["generated_sha256"] == KRevolvePins[Plane]
    )
    for Phase in Phases:
        Observed = Record["phases"][Phase]
        assert Observed["body_count"] == 1
        assert Document.parameters[0].value.value == Approx(
            Observed["angle_radians"], abs=1e-12
        )
        Measures = Observed["mass"]
        Center = tuple(Value * 1000 for Value in Measures["com"])
        assert Solid.topology.volume == Approx(Measures["volume"] * 1e9, rel=1e-10)
        assert Solid.topology.surface_area == Approx(Measures["area"] * 1e6, rel=1e-10)
        assert Solid.attributes["solidworks.body_centroid_mm"] == Approx(
            Center, abs=1e-9
        )


# a second edit from restored json must recover the initial geometry without reopening the original archive
@MarkTests.parametrize(("Plane", "Degrees"), (("Right", 129), ("Top", 263)))
@MarkTests.parametrize("Quick", (False, True), ids=("classic", "quick"))
@MarkTests.parametrize("Geometry", (False, True), ids=("design", "solid"))
def TestRevAngle(Plane: str, Degrees: int, Quick: bool, Geometry: bool) -> None:
    Original = ReadAngleCase(Plane, Quick, Geometry)
    Before = Original.to_json()
    (Driver,) = Original.parameters
    Initial = Driver.value.value
    assert isinstance(Initial, float)
    Target = ToRadians(Degrees)
    Changed = EditPartSizes(Original, {Driver.id: Target})
    assert Original.to_json() == Before
    Edited = RestoreAngle(Original, Changed, Target)
    VerifyRevEdit(Edited, Plane, ("edited", "reopen"))
    Returned = EditPartSizes(Edited, {Driver.id: Initial})
    assert Edited == Changed
    VerifyRevEdit(RestoreAngle(Original, Returned, Initial), Plane, ("open",))
