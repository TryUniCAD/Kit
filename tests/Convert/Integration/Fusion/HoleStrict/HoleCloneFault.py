from dataclasses import replace as Replace

from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Graph.GraphChecks import ResolveField
from convert.adapters.Fusion.Native.Graph.GraphValues import SeriesItems
from convert.adapters.Fusion.Native.Holes.Snapshot.ReadCacheSlots import ReadCacheSlots
from convert.Formats.Fusion.BrepCodec.Journal.Attributes.SketchAttrib import (
    SketchAttrib,
)
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.Snapshot.GeometryState import (
    GeometryState,
)
from convert.Formats.Fusion.DocumentCodec.EmitParsed import EmitParsed
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.EntityCodec.Model.ValueSeries import ValueSeries
from tests.Convert.Api.Fusion.Native.ChangeNative import ChangeField


# unchanged framing must not disguise contradictory attributes ownership or passive identity on an additional derived root
def HoleCloneFault(Payload: bytes, Fault: str) -> bytes:
    Model = ReadDocument(Payload)
    Snapshot = Model.Snapshots[0].Snapshot
    assert isinstance(Snapshot, GeometryState)
    Entities = list(Snapshot.Entities)
    if Fault in ("attribute", "owner"):
        Reference = next(
            Value
            for Value in sorted(ReadCacheSlots(Snapshot, 7))
            if isinstance(Entities[Value], SketchAttrib)
        )
        Attribute = Entities[Reference]
        assert isinstance(Attribute, SketchAttrib)
        Entities[Reference] = (
            Replace(
                Attribute,
                SourceLink=Replace(
                    Attribute.SourceLink, PrimaryId=Attribute.SourceLink.PrimaryId + 1
                ),
            )
            if Fault == "attribute"
            else Replace(Attribute, Links=Replace(Attribute.Links, OwnerRef=6))
        )
    elif Fault == "shared":
        Current, Retained = Entities[6], Entities[7]
        assert isinstance(Current, BodyNode) and isinstance(Retained, BodyNode)
        Entities[7] = Replace(Retained, FirstLump=Current.FirstLump)
    else:
        Graph = BuildGraph(Model)
        Generator = ResolveField(
            Graph,
            Graph.OneClass("BRepSerializer"),
            "topEntityPIDGenerator",
            "PassiveIdGenerator",
        )
        ScanOrder = SeriesItems(Generator.Fields["scanOrderIndex"])
        if Fault == "passive":
            Model = ChangeField(
                Model,
                Generator.ObjectId,
                "scanOrderIndex",
                ValueSeries((*ScanOrder[:-1], ScanOrder[0])),
            )
        elif Fault == "allocation":
            Model = ChangeField(
                Model,
                Generator.ObjectId,
                "addressOfTopEntities",
                ValueSeries(SeriesItems(Generator.Fields["addressOfTopEntities"])[:-1]),
            )
        else:
            assert Fault == "current"
            Model = ChangeField(
                Model, Graph.OneClass("MSketch").ObjectId, "bodyId", ScanOrder[-1]
            )
    Snapshot = Replace(Snapshot, Entities=tuple(Entities))
    return EmitParsed(
        Replace(Model, Snapshots=(Replace(Model.Snapshots[0], Snapshot=Snapshot),))
    )
