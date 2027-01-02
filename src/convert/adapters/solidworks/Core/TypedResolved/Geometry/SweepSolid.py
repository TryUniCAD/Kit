from math import isfinite as IsFinite
from typing import cast as CastValue

from convert.Geometry.SweptTube.BuildQuarter import BuildQuarter
from convert.Geometry.SweptTube.QuarterMetric import MeasureQuarter
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Header.HeaderFields import KHeaderVersion
from convert.adapters.solidworks.Archive.Header.ReadNativeHeader import ReadHeaderGraph
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Container.Classic.PartCompression import (
    KClassicMode,
    KQuickMode,
)
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Container.Format import KGhostPartition
from convert.adapters.solidworks.Core.Preparation.MakePartRecipe import KPartStamp
from convert.adapters.solidworks.Core.Preparation.Sweeps.BuildSweepPart import (
    BuildSweepPart,
)
from convert.adapters.solidworks.Core.Preparation.Sweeps.SweepIntent import SweepIntent
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ColdRectangle import (
    KCacheStation,
)
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordTopology import TopologyCounts


# a later native revision or a second authoring event must keep the ordinary saved body reader
def HasSweepStamp(Archive: SldprtArchive) -> bool:
    try:
        Header = ReadHeaderGraph(Archive.require("Header2"), KHeaderVersion)
        Entry = ArchiveNode.RequireNode(Header.FieldsValue["f20"])
        for _ in range(2):
            Items = Entry.FieldsValue["items"]
            if not isinstance(Items, tuple):
                return False
            (Child,) = CastValue(tuple[object, ...], Items)
            Entry = ArchiveNode.RequireNode(Child)
        return Entry.FieldsValue.get("operation") == KPartStamp
    except (KeyError, TypeError, ValueError):
        return False


# both the section sheet and the ghost world contain compressed data that must agree under one complete encoder
def ProveSweep(
    Archive: SldprtArchive,
    Design: CadDocument,
    Settings: PartBuildInput,
    PlanValue: SweepIntent,
) -> None:
    Stations = tuple(
        Entry.name for Entry in Archive.records if KCacheStation.fullmatch(Entry.name)
    )
    if Stations != (KGhostPartition,):
        raise ValueError("Quarter sweep requires exactly its original wire partition")
    Ordered = tuple((Record.name, Record.data) for Record in Archive.records)
    for Classic, Quick in ((True, False), (False, True), (False, False)):
        PriorClassic = KClassicMode.set(Classic)
        PriorQuick = KQuickMode.set(Quick)
        try:
            Generated = BuildSweepPart(Design, Settings, PlanValue)
        finally:
            KQuickMode.reset(PriorQuick)
            KClassicMode.reset(PriorClassic)
        if Ordered == tuple(Generated.StreamsValue.items()):
            return
    raise ValueError("Generated sweep streams disagree with the complete design")


# the toroidal wall and both caps must use the section and path radii that recreated the two support packets
def SweepSolid(
    PlanValue: SweepIntent, BodyId: str
) -> tuple[BrepModel, TopologyCounts, SpaceVector, float]:
    SectionRadius = PlanValue.SectionValue.Radius * 1000.0
    PathRadius = PlanValue.PathValue.Radius * 1000.0
    Measures = MeasureQuarter(SectionRadius, PathRadius)
    Model = BuildQuarter(BodyId, SectionRadius, PathRadius)
    MassValue = PlanValue.DensityValue * (Measures.VolumeValue * 1e-9)
    if not IsFinite(MassValue) or MassValue <= 0.0:
        raise ValueError("Quarter sweep mass must be positive and finite")
    Summary = TopologyCounts(
        solid_count=len(Model.bodies),
        shell_count=len(Model.shells),
        face_count=len(Model.faces),
        edge_count=len(Model.edges),
        vertex_count=len(Model.vertices),
        volume=Measures.VolumeValue,
        surface_area=Measures.AreaValue,
        bounding_box=Measures.BoundsValue,
        valid=True,
    )
    return Model, Summary, Measures.CenterValue, MassValue
