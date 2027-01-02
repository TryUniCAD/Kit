from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.ReadAnnChains import ReadCircleArc
from convert.adapters.solidworks.Core.TypedResolved.ReadAnnTargets import ReadAnnTargets
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from interchange.geometry.Models.Sketch import Sketch


# the two seams must close separately around the same fixed point even after translating the sketch
def AssertArcOwners(
    SketchValue: ArchiveNode, Expected: Sketch, Sizes: tuple[float, float]
) -> set[object]:
    Fields = SketchValue.FieldsValue
    Points = NativeRows(Fields["points"])
    Curves = NativeRows(Fields["arcs"])
    assert Fields["npoints"] == len(Points) == 3
    assert Fields["narcs"] == len(Curves) == 2
    (Fixed,) = NativeRows(NativeRecord(Fields["dims"])["log_g1"])
    Relation = NativeRecord(Fixed["d"])
    assert Relation["f80"] == 17
    assert RequireNative(Relation["h1"], "sgPointHandle").FieldsValue["idx"] == 0
    Point, Inner, Outer = Expected.entities
    Circles = tuple(
        ReplaceValue(Entity, attributes={**Entity.attributes, "object_index": Index})
        for Index, Entity in enumerate((Outer, Inner), start=1)
    )
    Indexed = ReplaceValue(Expected, entities=(Point, *Circles))
    Targets = ReadAnnTargets(SketchValue, Circles)
    Owners: set[object] = set()
    for Index, (Curve, Label, Radius) in enumerate(
        zip(Curves, ("OuterRadius", "InnerRadius"), Sizes, strict=True), start=1
    ):
        Member, Center, Marker, Entity = ReadCircleArc(Curve, Points, Indexed)
        assert (Member, Center, Marker) == (Index, 0, Index)
        Driver, Parameter, Target = Targets[Label]
        assert Target is Entity
        assert Parameter.FieldsValue["f58"] == Radius * 0.001
        Owners.add(Driver.FieldsValue["f50"])
    assert len(Owners) == 2
    return Owners
