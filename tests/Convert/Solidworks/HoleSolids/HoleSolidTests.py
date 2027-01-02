from dataclasses import replace as ReplaceValue

from pytest import mark as MarkTests

from convert.api.PreviewHole import PreviewHole, SimpleHoleSpec
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Records.RecordTopology import TopologyCounts
from tests.Convert.Solidworks.HoleSolids.CheckHoleMass import CheckHoleMass
from tests.Convert.Solidworks.HoleSolids.CheckHolePlan import CheckHolePlan
from tests.Convert.Solidworks.HoleSolids.CheckHoleShell import CheckHoleShell


# the solved and design only projections must agree on every driving input after neutral serialization
def AssertPreview(Sizes: SimpleHoleSpec) -> CadDocument:
    Design = PreviewHole(Sizes, IncludeBrep=False)
    Solved = PreviewHole(Sizes)
    assert Design.brep is None and Design.bodies[0].topology == TopologyCounts()
    assert "solidworks.body_centroid_mm" not in Design.bodies[0].attributes
    assert Design == ReplaceValue(Solved, brep=None, bodies=Design.bodies)
    assert Design.bodies[0].id == Solved.bodies[0].id
    Restored = CadDocument.from_json(Design.to_json())
    Complete = CadDocument.from_json(Solved.to_json())
    assert Restored == Design and Complete == Solved
    CheckHolePlan(Restored, Sizes)
    CheckHolePlan(Complete, Sizes)
    CheckHoleShell(Complete, Sizes)
    CheckHoleMass(Complete.bodies[0], Sizes)
    return Complete


# the four published diameter changes must alter removed volume and preserve placement under both termination modes
@MarkTests.parametrize(
    ("Diameter", "Edited"),
    ((4.0, 4.2), (6.0, 8.0), (7.25, 7.6125), (8.0, 7.6)),
)
@MarkTests.parametrize("Depth", (5.0, None), ids=("blind", "through"))
def TestHoleWitness(Diameter: float, Edited: float, Depth: float | None) -> None:
    Sizes = SimpleHoleSpec(40.0, 20.0, 10.0, 10.0, 10.0, Diameter, Depth)
    Before = AssertPreview(Sizes)
    After = AssertPreview(ReplaceValue(Sizes, Diameter=Edited))
    assert Before.source.sha256 != After.source.sha256
    assert Before.selections == After.selections
    assert Before.bodies[0].topology.volume != After.bodies[0].topology.volume
    assert tuple(Entry.id for Entry in Before.parameters) == tuple(
        Entry.id for Entry in After.parameters
    )


# unequal coordinates and different stock proportions expose swapped axes and incorrect cylinder moments
@MarkTests.parametrize(
    "Sizes",
    (
        SimpleHoleSpec(27.5, 48.25, 15.0, 19.125, 6.75, 4.5, 11.25),
        SimpleHoleSpec(72.0, 32.5, 8.75, 14.5, 21.75, 6.25, None),
    ),
)
def TestHoleOffset(Sizes: SimpleHoleSpec) -> None:
    _ = AssertPreview(Sizes)
