from dataclasses import replace as ReplaceValue

from pytest import raises as RaisesError

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Container.Format import KPartFormatId
from convert.api.EditJoinedPart import (
    EditJoinedPart,
    PreviewJoined,
    ProjectJoined,
    RestoreJoined,
)
from tests.Convert.Solidworks.JoinedSolids.JoinedReadTests import JoinedBytes
from tests.Convert.Solidworks.JoinedSolids.JoinedView import KPlate, KRaised


# the projection must verify every supplied view even when both rectangles and depths look plausible
def TestJoinedCold() -> None:
    Source = OpenDocument(JoinedBytes(True), source_format=KPartFormatId)
    assert Source.brep is not None
    Model = Source.brep
    First, *Others = Model.faces
    Flipped = ReplaceValue(First, same_sense=not First.same_sense)
    Stale = ReplaceValue(Model, faces=(Flipped, *Others))
    Metadata = {**Source.metadata, "solidworks_source_bytes": JoinedBytes(False)}
    Plate, Raised = Source.feature_timeline
    Orphan = ReplaceValue(Raised, input_feature_ids=())
    for Damaged in (
        ReplaceValue(Source, metadata=Metadata),
        ReplaceValue(Source, feature_timeline=(Plate, Orphan)),
        ReplaceValue(Source, brep=Stale),
    ):
        with RaisesError(ValueError):
            _ = ProjectJoined(Damaged)


# changing original dimensions by even one binary step must invalidate restoration and subsequent edits
def TestJoinedProof() -> None:
    Source = OpenDocument(
        JoinedBytes(True), source_format=KPartFormatId, include_brep=False
    )
    First, Second = Source.parameters
    Edited = EditJoinedPart(Source, {Second.id: 25.0})
    Plate, Raised = Edited.sketches
    Depths = {First.id: KPlate[4] * 0.001, Second.id: Second.value.value}
    assert Depths[First.id] != First.value.value
    Bounds = {Plate.id: KPlate[:4], Raised.id: (-5.0, 9.0, 6.0, 18.0)}
    for Record in (
        {"solidworks.join_depths_m": Depths},
        {"solidworks.join_bounds_mm": Bounds},
        {"solidworks_source_bytes": Source.metadata["solidworks_source_bytes"]},
    ):
        Forged = ReplaceValue(Edited, metadata={**Edited.metadata, **Record})
        with RaisesError(ValueError):
            _ = RestoreJoined(Forged)
    Changed = ReplaceValue(Edited.source, sha256="0" * 64)
    with RaisesError(ValueError):
        _ = PreviewJoined(ReplaceValue(Edited, source=Changed))
    with RaisesError(ValueError):
        _ = EditJoinedPart(
            ReplaceValue(Edited, sketches=(Raised, Plate)), {First.id: 8.0}
        )


# the two repeated dimension names are ambiguous and cannot replace driver or sketch identities
def TestJoinedIds() -> None:
    Source = OpenDocument(
        JoinedBytes(), source_format=KPartFormatId, include_brep=False
    )
    Baseline = ProjectJoined(Source)
    First, Second = Baseline.parameters
    Raised = Baseline.sketches[1]
    with RaisesError(ValueError):
        _ = EditJoinedPart(Baseline)
    for Wrong in (First.name, Raised.id, Second.owner_id):
        with RaisesError(ValueError):
            _ = EditJoinedPart(Baseline, {Wrong: 8.0})
    with RaisesError(ValueError):
        _ = EditJoinedPart(Baseline, Bounds={First.id: KRaised[:4]})
    for Invalid in (True, 0.0, -1.0, float("inf"), float("nan"), KRaised[4], 20.0):
        with RaisesError(ValueError):
            _ = EditJoinedPart(Baseline, {First.id: Invalid})


# a touching edge or collapsed side invalidates the interior ledge even for a positive new depth
def TestJoinedRims() -> None:
    Source = OpenDocument(
        JoinedBytes(), source_format=KPartFormatId, include_brep=False
    )
    Baseline = ProjectJoined(Source)
    Raised = Baseline.sketches[1]
    for Bounds in (
        (True, 9.0, 7.0, 18.0),
        (float("nan"), 9.0, 7.0, 18.0),
        (0.0, 9.0, 0.0, 18.0),
        (0.0, 18.0, 7.0, 9.0),
        (KPlate[0], 9.0, 7.0, 18.0),
        (0.0, 9.0, 7.0, KPlate[3] + 1.0),
    ):
        with RaisesError(ValueError):
            _ = EditJoinedPart(
                Baseline, {Baseline.parameters[1].id: 20.0}, Bounds={Raised.id: Bounds}
            )
