from convert.adapters.solidworks.Archive.Construction.Part.EmitPartArchive import (
    EmitPartArchive,
)
from convert.adapters.solidworks.Archive.Config.ConfigGraph import ConfigGraph
from convert.adapters.solidworks.Archive.Construction.Extrusion.CutGraph import CutGraph
from convert.adapters.solidworks.Archive.Construction.Metadata.KeywordDim import (
    KeywordDim,
)
from convert.adapters.solidworks.Archive.Construction.OffsetPlane.OffsetGraph import (
    OffsetGraph,
)
from convert.adapters.solidworks.Archive.Construction.OffsetPlane.OrderOffStreams import (
    OrderOffStreams,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakeCutKeys import (
    MakeCutKeys,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakePartKeys import (
    MakePartKeys,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.PartPlan import (
    KBuildPlan,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Construction.System.PartSystem import (
    PartSystem,
)
from convert.adapters.solidworks.Archive.Definition.ModelDefGraph import ModelDefGraph
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Resolved.ResolvedGraph import ResolvedGraph


# complete part serialization must use each real sdk stream owner and extend the exact configuration map without saved stream fallback
def EmitPartStreams(
    SystemValue: PartSystem,
    FeatureValues: tuple[ArchiveNode, ...],
    HeadersValue: tuple[ArchiveNode, ArchiveNode, ArchiveNode],
    DefinitionValue: ModelDefGraph,
    InputValue: PartBuildInput,
    PlanValue: KBuildPlan,
    SketchDims: tuple[KeywordDim, ...] = (),
    *,
    OffsetValue: OffsetGraph | None = None,
    CutValue: CutGraph | None = None,
    CutSketchDims: tuple[KeywordDim, ...] = (),
) -> tuple[dict[str, bytes], ConfigGraph, ResolvedGraph]:
    Keywords = MakePartKeys(
        SystemValue,
        FeatureValues,
        InputValue,
        PlanValue,
        SketchDims,
        AdditionalRows=(
            MakeCutKeys(CutValue, CutSketchDims, InputValue.DocumentUnits.LengthUnit)
            if CutValue is not None
            else ()
        ),
        OffsetValue=OffsetValue,
    )
    if CutValue is not None:
        FeatureValues += (CutValue.ProfileValue.ProfileValue, CutValue.FeatureValue)
    Streams, Config, Resolved = EmitPartArchive(
        SystemValue,
        FeatureValues,
        HeadersValue,
        DefinitionValue,
        InputValue,
        Keywords,
    )
    return (
        OrderOffStreams(Streams) if OffsetValue is not None else Streams,
        Config,
        Resolved,
    )
