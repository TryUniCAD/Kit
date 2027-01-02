from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Construction.Circles.CircleInput import (
    CircleInput,
)
from convert.adapters.solidworks.Archive.Construction.ThroughAll.ThroughStock import (
    ThroughStock,
)
from convert.adapters.solidworks.Core.Preparation.StockCut.TwoStockPlan import (
    TwoStockPlan,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Stocks.StockShape import (
    StockShape,
)
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureBody import DesignBody
from interchange.Records.RecordTopology import TopologyCounts


# a body keeps its native atom and final feature while receiving only the topology and mass properties of its own solid
def AttachStock(
    BodyValue: DesignBody, Stock: ThroughStock, Cutter: CircleInput | None
) -> tuple[DesignBody, BrepModel]:
    (Model, Volume, AreaValue, Bounds), Center = StockShape(Stock, BodyValue.id, Cutter)
    Summary = TopologyCounts(
        solid_count=len(Model.bodies),
        shell_count=len(Model.shells),
        face_count=len(Model.faces),
        edge_count=len(Model.edges),
        vertex_count=len(Model.vertices),
        volume=Volume,
        surface_area=AreaValue,
        bounding_box=Bounds,
        valid=True,
    )
    Attributes = FreezeMapping(
        {
            **BodyValue.attributes,
            "solidworks.body_centroid_mm": (Center.x, Center.y, Center.z),
        }
    )
    return ReplaceValue(BodyValue, topology=Summary, attributes=Attributes), Model


# source and constructor order differ so the two body identities must agree before the shells are combined
def StockSolids(Document: CadDocument, PlanValue: TwoStockPlan) -> CadDocument:
    Selected, Unchanged = Document.bodies
    Front, Right = PlanValue.StockValues
    if (Selected.id, Unchanged.id) != (
        PlanValue.ResultBodyId,
        Right.BodyId,
    ) or Selected.id == Unchanged.id:
        raise ValueError("Selected cut disagrees with the two stock body owners")
    Result, First = AttachStock(Selected, Front, PlanValue.CircleValue)
    Loose, Other = AttachStock(Unchanged, Right, None)
    Model = BrepModel(
        curves=(*First.curves, *Other.curves),
        pcurves=(*First.pcurves, *Other.pcurves),
        surfaces=(*First.surfaces, *Other.surfaces),
        vertices=(*First.vertices, *Other.vertices),
        edges=(*First.edges, *Other.edges),
        coedges=(*First.coedges, *Other.coedges),
        loops=(*First.loops, *Other.loops),
        wires=(*First.wires, *Other.wires),
        faces=(*First.faces, *Other.faces),
        face_uses=(*First.face_uses, *Other.face_uses),
        shells=(*First.shells, *Other.shells),
        shell_uses=(*First.shell_uses, *Other.shell_uses),
        regions=(*First.regions, *Other.regions),
        bodies=(*First.bodies, *Other.bodies),
    )
    if Model.validate(frozenset((Result.id, Loose.id))):
        raise ValueError("Invalid generated stock body ownership")
    return ReplaceValue(Document, bodies=(Result, Loose), brep=Model)
