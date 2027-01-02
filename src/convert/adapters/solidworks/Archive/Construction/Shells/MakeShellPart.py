from dataclasses import replace as ReplaceValue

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
from convert.adapters.solidworks.Archive.Construction.Shells.MakeShellKey import (
    MakeShellKey,
)
from convert.adapters.solidworks.Archive.Construction.Shells.MakeShellMut import (
    MakeShellMut,
)
from convert.adapters.solidworks.Archive.Construction.Shells.OpenShellPlan import (
    OpenShellPlan,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Container.Container import BuildSldprt
from interchange.document.Models.DocumentModel import CadDocument


# the open shell extends freshly generated stock and every complete part stream
def MakeShellPart(
    DocumentValue: CadDocument, InputValue: PartBuildInput, PlanValue: OpenShellPlan
) -> PartCandidate:
    StockPlan = PlanValue.StockValue
    CheckPartInput(DocumentValue, InputValue, StockPlan, (PlanValue.FeatureName,))
    Candidate = MakeBlindByPlan(DocumentValue, InputValue, StockPlan)
    Feature, Driver = MakeShellMut(Candidate, PlanValue, InputValue)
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
            AdditionalRows=(MakeShellKey(Feature, Driver),),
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
