from pytest import mark as TestMark

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Container.Format import KPartFormatId
from convert.api.EditJoinedPart import (
    EditJoinedPart,
    PreviewJoined,
    ProjectJoined,
    RestoreJoined,
)
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.JoinedEdits.MovedPair import (
    AssertMoved,
    AssertRise,
    KInner,
    KOuter,
)
from tests.Convert.Solidworks.JoinedSolids.JoinedReadTests import JoinedBytes
from tests.Convert.Solidworks.JoinedSolids.JoinedView import (
    AssertHistory,
    AssertMeasures,
    AssertProfile,
    AssertShell,
    KPlate,
)


# both read modes must validate the original before changing the two depths and both outlines together
@TestMark.parametrize("IncludeBrep", (False, True))
@TestMark.parametrize("Metres", (False, True))
def TestJoinedShift(IncludeBrep: bool, Metres: bool) -> None:
    Payload = JoinedBytes(Metres)
    Source = OpenDocument(
        Payload, source_format=KPartFormatId, include_brep=IncludeBrep
    )
    Original = Source.to_json()
    Baseline = ProjectJoined(CadDocument.from_json(Original))
    AssertHistory(Baseline, 0.00637 if Metres else KPlate[4] * 0.001)
    assert Baseline.source.sha256 == Source.source.sha256
    assert Source.metadata["solidworks_source_bytes"] == Payload
    assert "solidworks_source_bytes" not in Baseline.metadata and Baseline.brep is None
    First, Second = Source.parameters
    Plate, Raised = Source.sketches
    Edited = EditJoinedPart(
        Source,
        {First.id: 20.0, Second.id: 28.0},
        Bounds={Raised.id: KInner, Plate.id: KOuter},
    )
    Reloaded = CadDocument.from_json(Edited.to_json())
    AssertMoved(Baseline, Reloaded)
    Preview = PreviewJoined(Reloaded)
    AssertRise(CadDocument.from_json(Preview.to_json()))
    Restored = RestoreJoined(Reloaded)
    assert Restored.to_json() == Baseline.to_json()
    AssertMeasures(PreviewJoined(Restored).bodies[0])
    assert Source.to_json() == Original and Reloaded.to_json() == Edited.to_json()


# an independent raised edit must not round the original plate driver through millimetres
def TestJoinedSteps() -> None:
    Source = OpenDocument(JoinedBytes(True), source_format=KPartFormatId)
    Baseline = ProjectJoined(Source)
    First, Second = Baseline.parameters
    Plate, Raised = Baseline.sketches
    Taller = EditJoinedPart(Baseline, {Second.id: 25.0})
    assert Taller.sketches == Baseline.sketches
    assert Taller.parameters[0] == First and First.value.value == 0.00637
    assert Taller.parameters[1].value.value == 0.025
    Shift = (-12.0, 10.0, 7.0, 16.0)
    Changed = EditJoinedPart(
        CadDocument.from_json(Taller.to_json()), Bounds={Raised.id: Shift}
    )
    assert Changed.parameters == Taller.parameters and Changed.sketches[0] == Plate
    Preview = PreviewJoined(Changed)
    assert Preview.brep is not None
    AssertProfile(Preview.sketches[1], (Shift[0], Shift[1], Shift[2], Shift[3], 25.0))
    AssertShell(Preview.brep, Preview.bodies[0])
    assert RestoreJoined(Changed).to_json() == Baseline.to_json()
