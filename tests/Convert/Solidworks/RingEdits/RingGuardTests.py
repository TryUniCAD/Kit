from dataclasses import replace as ReplaceValue
from math import nextafter as NextFloat

from pytest import raises as RaisesError

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Container.Format import KPartFormatId
from convert.api.EditRingPart import EditRingPart, PreviewRing, ProjectRing, RestoreRing
from convert.Commands.Qualified.ProjectPartJson import KPartEpoch, KPartLocator
from convert.Commands.Qualified.Ring.RingProjection import KRingLengths
from interchange.geometry.Models.GeometryCurves import CircleGeometry, PointGeometry
from interchange.geometry.Models.VectorPlane import PlaneVector
from tests.Convert.Solidworks.RingEdits.EditableRing import KCenter, KEdited, ReadRing
from tests.Convert.Solidworks.RingRead.RingReadTests import RingBytes


# a native opening must still agree with its retained file before any view can discard it
def TestRingInput() -> None:
    Source = ReadRing(IncludeBrep=True)
    Model = Source.brep
    assert Model is not None
    First, *Others = Model.faces
    Flipped = ReplaceValue(First, same_sense=not First.same_sense)
    Stale = ReplaceValue(Model, faces=(Flipped, *Others))
    Metadata = {
        **Source.metadata,
        "solidworks_source_bytes": RingBytes(KCenter, KEdited),
    }
    (Result,) = Source.bodies
    Changed = ReplaceValue(Result, topology=ReplaceValue(Result.topology, volume=1.0))
    for Damaged in (
        ReplaceValue(Source, metadata=Metadata),
        ReplaceValue(Source, brep=Stale),
        ReplaceValue(Source, bodies=(Changed,)),
    ):
        with RaisesError(ValueError):
            _ = ProjectRing(Damaged)


# replacing an original driver or save identity must prevent an apparently successful restoration
def TestRingProof() -> None:
    Source = ReadRing()
    Owners = {Driver.name: Driver.id for Driver in Source.parameters}
    Edited = EditRingPart(Source, {Owners["D1"]: 16.5})
    Values = {Driver.id: Driver.value.value for Driver in Source.parameters}
    Records: tuple[dict[str, object], ...] = (
        {KRingLengths: {**Values, Owners["InnerRadius"]: 4.125}},
        {KRingLengths: {**Values, Owners["D1"]: 16.5}},
        {KRingLengths: {Owners["D1"]: 12.75}},
        {KPartEpoch: 1795164618},
        {KPartLocator: r"C:\Elsewhere\Ring.SLDPRT"},
        {"solidworks_source_bytes": Source.metadata["solidworks_source_bytes"]},
    )
    for Record in Records:
        Damaged = ReplaceValue(Edited, metadata={**Edited.metadata, **Record})
        with RaisesError(ValueError):
            _ = RestoreRing(Damaged)
    Changed = ReplaceValue(Edited.source, sha256="0" * 64)
    with RaisesError(ValueError):
        _ = PreviewRing(ReplaceValue(Edited, source=Changed))


# moving every point together preserves a concentric profile but exceeds the three permitted length edits
def TestRingMoved() -> None:
    Model = ProjectRing(ReadRing())
    (Profile,) = Model.sketches
    Point, Inner, Outer = Profile.entities
    Shift = PlaneVector(2.5, 6.75)
    Entities = (
        ReplaceValue(Point, geometry=PointGeometry(Shift)),
        ReplaceValue(Inner, geometry=CircleGeometry(Shift, 4.0)),
        ReplaceValue(Outer, geometry=CircleGeometry(Shift, 9.0)),
    )
    Moved = ReplaceValue(Profile, entities=Entities)
    Invalid = ReplaceValue(Model, sketches=(Moved,))
    assert Invalid.validate() == ()
    with RaisesError(ValueError):
        _ = PreviewRing(Invalid)


# an inconsistent circle or depth cannot be repaired by overwriting its driver in the request
def TestRingStale() -> None:
    Model = ProjectRing(ReadRing())
    Owners = {Driver.name: Driver.id for Driver in Model.parameters}
    (Profile,) = Model.sketches
    Point, Inner, Outer = Profile.entities
    Curve = Inner.geometry
    assert isinstance(Curve, CircleGeometry)
    Changed = ReplaceValue(Inner, geometry=ReplaceValue(Curve, radius=5.0))
    Stale = ReplaceValue(Profile, entities=(Point, Changed, Outer))
    OuterSize, InnerSize, Depth = Model.parameters
    Longer = ReplaceValue(Depth, value=ReplaceValue(Depth.value, value=14.0))
    for Damaged in (
        ReplaceValue(Model, sketches=(Stale,)),
        ReplaceValue(Model, parameters=(OuterSize, InnerSize, Longer)),
    ):
        with RaisesError(ValueError):
            _ = EditRingPart(Damaged, {Owners["InnerRadius"]: 5.0, Owners["D1"]: 14.0})


# invalid identities and collapsed or inverted walls must reject the entire edit without changing the prior design
def TestRingLimits() -> None:
    Baseline = ProjectRing(ReadRing())
    Original = Baseline.to_json()
    Owners = {Driver.name: Driver.id for Driver in Baseline.parameters}
    Inner, Outer, Depth = Owners["InnerRadius"], Owners["OuterRadius"], Owners["D1"]
    Changes: tuple[dict[str, float], ...] = (
        {},
        {"InnerRadius": 5.0},
        {Baseline.sketches[0].id: 5.0},
        {Baseline.feature_timeline[0].id: 5.0},
        {Inner: 5.0, "missing": 8.0},
        {Inner: True},
        {Outer: float("inf")},
        {Depth: float("nan")},
        {Depth: 0.0},
        {Inner: -1.0},
        {Inner: 9.0},
        {Outer: 3.5},
        {Depth: 8.0, Inner: 6.0, Outer: 6.0},
        {Depth: 6.0, Inner: 7.0, Outer: 5.0},
    )
    for Invalid in Changes:
        with RaisesError(ValueError):
            _ = EditRingPart(Baseline, Invalid)
        assert Baseline.to_json() == Original


# a simultaneous edit cannot discard the bore wall when the translated seams round to the same point
def TestRingWall() -> None:
    Payload = RingBytes((2.0, -3.0), (4.0, 9.0, 8.0))
    Source = OpenDocument(Payload, source_format=KPartFormatId, include_brep=False)
    Baseline = ProjectRing(Source)
    Original = Baseline.to_json()
    Owners = {Driver.name: Driver.id for Driver in Baseline.parameters}
    Values = {Owners["InnerRadius"]: 3.0, Owners["OuterRadius"]: NextFloat(3.0, 4.0)}
    with RaisesError(ValueError, match="seams and bounds must remain distinct"):
        _ = EditRingPart(Baseline, Values)
    assert Baseline.to_json() == Original
    assert RestoreRing(Baseline) == Baseline
