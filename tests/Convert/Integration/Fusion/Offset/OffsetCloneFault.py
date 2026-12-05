from dataclasses import replace as Replace

from convert.adapters.Fusion.Native.Graph.BuildGraph import BuildGraph
from convert.adapters.Fusion.Native.Graph.GraphChecks import ResolveField
from convert.adapters.Fusion.Native.Graph.GraphValues import SeriesItems
from convert.adapters.Fusion.Native.Offsets.OffsetSnapSlots import OffsetSnapSlots
from convert.Formats.Fusion.BrepCodec.Journal.Attributes.SketchAttrib import (
    SketchAttrib,
)
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.PlaneNode import PlaneNode
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable
from convert.Formats.Fusion.BrepCodec.Journal.Snapshot.GeometryState import (
    GeometryState,
)
from convert.Formats.Fusion.DocumentCodec.EmitParsed import EmitParsed
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.Formats.Fusion.EntityCodec.Model.ValueSeries import ValueSeries
from tests.Convert.Api.Fusion.Native.ChangeNative import ChangeField


# actual duplicate source records must not hide contradictory geometry attributes ownership or passive allocation behind valid archive framing
def AlterClone(Payload: bytes, Fault: str) -> bytes:
    Model = ReadDocument(Payload)
    Snapshot = Model.Snapshots[0].Snapshot
    assert isinstance(Snapshot, GeometryState)
    Slots = tuple(range(len(Snapshot.Entities)))
    Owned = sorted(
        OffsetSnapSlots(LiveTable(0, Snapshot.Entities, Slots, Slots, Slots), 5)
    )
    Entities = list(Snapshot.Entities)
    if Fault in ("attribute", "owner"):
        Reference = next(
            Index for Index in Owned if isinstance(Entities[Index], SketchAttrib)
        )
        Value = Entities[Reference]
        assert isinstance(Value, SketchAttrib)
        Entities[Reference] = (
            Replace(
                Value,
                SourceLink=Replace(
                    Value.SourceLink, PrimaryId=Value.SourceLink.PrimaryId + 1
                ),
            )
            if Fault == "attribute"
            else Replace(Value, Links=Replace(Value.Links, OwnerRef=4))
        )
    elif Fault == "geometry":
        Reference = next(
            Index for Index in Owned if isinstance(Entities[Index], PlaneNode)
        )
        Value = Entities[Reference]
        assert isinstance(Value, PlaneNode)
        Entities[Reference] = Replace(
            Value, OriginCm=(*Value.OriginCm[:2], Value.OriginCm[2] + 0.125)
        )
    elif Fault == "shared":
        Current, Retained = Entities[4], Entities[5]
        assert isinstance(Current, BodyNode) and isinstance(Retained, BodyNode)
        Entities[5] = Replace(Retained, FirstLump=Current.FirstLump)
    else:
        Model = AlterBinding(Model, Fault)
    return EmitParsed(
        Replace(
            Model,
            Snapshots=(
                Replace(
                    Model.Snapshots[0],
                    Snapshot=Replace(Snapshot, Entities=tuple(Entities)),
                ),
            ),
        )
    )


# allocation and active consumer contradictions must remain explicit typed field changes before crossing the archive reader boundary
def AlterBinding(Model: DocumentModel, Fault: str) -> DocumentModel:
    Graph = BuildGraph(Model)
    Generator = ResolveField(
        Graph,
        Graph.OneClass("BRepSerializer"),
        "topEntityPIDGenerator",
        "PassiveIdGenerator",
    )
    ScanOrder = SeriesItems(Generator.Fields["scanOrderIndex"])
    if Fault == "passive":
        return ChangeField(
            Model,
            Generator.ObjectId,
            "scanOrderIndex",
            ValueSeries((*ScanOrder[:-1], ScanOrder[0])),
        )
    if Fault == "allocation":
        return ChangeField(
            Model,
            Generator.ObjectId,
            "addressOfTopEntities",
            ValueSeries(SeriesItems(Generator.Fields["addressOfTopEntities"])[:-1]),
        )
    if Fault == "current":
        return ChangeField(
            Model, Graph.OneClass("MSketch").ObjectId, "bodyId", ScanOrder[-1]
        )
    assert Fault == "region"
    return ChangeField(
        Model, Graph.OneClass("SketchRegionRef").ObjectId, "caches", ValueSeries(())
    )
