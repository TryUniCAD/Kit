from convert.adapters.base.ContractTypes import KTargetType
from convert.adapters.base.WriteOptions import WriteOptions
from convert.adapters.solidworks.Archive.Construction.Datums.MakeHingeMut import (
    MakeHingeMut,
)
from convert.adapters.solidworks.Archive.Construction.Part.EmitPartArchive import (
    EmitPartArchive,
)
from convert.adapters.solidworks.Archive.Definition.Construction.MakePartDef import (
    MakePartDef,
)
from convert.adapters.solidworks.Container.Container import BuildSldprt
from convert.adapters.solidworks.Core.Preparation.CheckPartOpts import CheckPartOpts
from convert.adapters.solidworks.Core.Preparation.Joined.MakeJoinGraph import (
    MakeJoinGraph,
)
from convert.adapters.solidworks.Core.Preparation.Joined.MakeJoinHeaders import (
    BindJoinLogsMut,
)
from convert.adapters.solidworks.Core.Preparation.Joined.PrepareJoined import (
    JoinedInputs,
)
from convert.adapters.solidworks.Core.Preparation.JoinedAxis.AxisKeywords import (
    AxisKeywords,
)
from convert.adapters.solidworks.Core.Preparation.JoinedAxis.PlanAxis import PlanAxis
from convert.adapters.solidworks.Core.Preparation.StockCut.StockCandidate import (
    StockCandidate,
)
from interchange.document.Models.DocumentModel import CadDocument


# the axis shares the final stock allocator and two physical headers without becoming a solid producer
def PrepareAxis(
    DocumentValue: CadDocument,
    SinkValue: KTargetType,
    WrittenAt: int,
    Options: WriteOptions | None = None,
) -> StockCandidate:
    Settings = CheckPartOpts(Options)
    Intent = PlanAxis(DocumentValue)
    Inputs = JoinedInputs(
        DocumentValue,
        SinkValue,
        WrittenAt,
        Settings,
        Intent.Plate,
        Intent.Raised,
        Intent.AxisName,
    )
    Graph = MakeJoinGraph(Inputs, Intent.Plate, Intent.Raised)
    Hinge, Headers = MakeHingeMut(
        Graph.SystemValue, Inputs, Graph.Allocator, Intent.AxisName, Intent.BoundsValue
    )
    BindJoinLogsMut(Graph, Inputs, Headers, Hinge)
    Streams, _, _ = EmitPartArchive(
        Graph.SystemValue,
        (*Graph.RootValues, Hinge),
        Headers,
        MakePartDef(Inputs.DefinitionValue, Inputs.DensityValue),
        Inputs,
        AxisKeywords(Graph, Inputs, Hinge),
    )
    return StockCandidate(Streams, BuildSldprt(Streams, FormatVersion=4))
