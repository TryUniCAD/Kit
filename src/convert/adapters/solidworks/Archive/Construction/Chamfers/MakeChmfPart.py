from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Construction.Chamfers.MakeChmfGraph import (
    MakeChmfMut,
)
from convert.adapters.solidworks.Archive.Construction.Chamfers.ChmfPlan import ChmfPlan
from convert.adapters.solidworks.Archive.Construction.Dimensions.DimensionGraph import (
    DimensionGraph,
)
from convert.adapters.solidworks.Archive.Construction.Metadata.KeywordDim import (
    KeywordDim,
)
from convert.adapters.solidworks.Archive.Construction.Metadata.KeywordFeature import (
    KeywordFeature,
)
from convert.adapters.solidworks.Archive.Construction.Metadata.MakeMgrHeader import (
    MakeMgrHeader,
)
from convert.adapters.solidworks.Archive.Construction.Part.CheckPartInput import (
    CheckPartInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.EmitPartArchive import (
    EmitPartArchive,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakeBlindPart import (
    MakeBlindByPlan,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakePartKeys import (
    MakePartKeys,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartCandidate import (
    PartCandidate,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import (
    FieldInt,
    ReadNodeName,
)
from convert.adapters.solidworks.Container.Container import BuildSldprt
from interchange.document.Models.DocumentModel import CadDocument


# the keyword index uses the actual live owner and each generated native parameter
def MakeChmfKey(
    Feature: ArchiveNode,
    Drivers: tuple[DimensionGraph, ...],
) -> KeywordFeature:
    return KeywordFeature(
        FieldInt(Feature.FieldsValue, "f08"),
        ReadNodeName(Feature),
        "Chamfer",
        "Feature",
        tuple(
            KeywordDim(
                ReadNodeName(Driver.ParameterValue),
                RequireScalar(Driver.ParameterValue.FieldsValue["f58"]) * 1000,
                None,
            )
            for Driver in Drivers
        ),
        (),
        None,
        None,
    )


# the ordinary chamfer extends the same freshly generated stock and all complete part streams
def MakeChmfPart(
    DocumentValue: CadDocument, InputValue: PartBuildInput, PlanValue: ChmfPlan
) -> PartCandidate:
    StockPlan = PlanValue.StockValue
    CheckPartInput(DocumentValue, InputValue, StockPlan, (PlanValue.FeatureName,))
    Candidate = MakeBlindByPlan(DocumentValue, InputValue, StockPlan)
    Feature, Drivers = MakeChmfMut(Candidate, PlanValue, InputValue)
    Manager = MakeMgrHeader(
        Candidate.SystemValue.ManagerValue, InputValue.OutputValue.SavedAt
    )
    Roots = tuple(
        ArchiveNode.RequireNode(Value) for Value in Candidate.ResolvedValue.RootsValue
    )
    Streams, Config, Resolved = EmitPartArchive(
        Candidate.SystemValue,
        (*Roots, Feature),
        (Candidate.HeaderValue, Candidate.TopHeader, Manager),
        Candidate.DefinitionValue,
        InputValue,
        MakePartKeys(
            Candidate.SystemValue,
            Roots,
            InputValue,
            StockPlan,
            AdditionalRows=(MakeChmfKey(Feature, Drivers),),
        ),
    )
    return ReplaceValue(
        Candidate,
        ManagerHeader=Manager,
        ConfigValue=Config,
        ResolvedValue=Resolved,
        StreamsValue=Streams,
        BytesValue=BuildSldprt(Streams, FormatVersion=4),
    )
