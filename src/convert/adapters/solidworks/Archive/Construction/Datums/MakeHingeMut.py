from convert.adapters.solidworks.Archive.Construction.Configuration.SetCfgStampMut import (
    SetCfgStampMut,
)
from convert.adapters.solidworks.Archive.Construction.Datums.MakeHingePick import (
    MakeHingePick,
)
from convert.adapters.solidworks.Archive.Construction.Datums.PutHingeViews import (
    PutHingeViews,
)
from convert.adapters.solidworks.Archive.Construction.Dimensions.MakePoint import (
    MakePoint,
)
from convert.adapters.solidworks.Archive.Construction.Nodes.AtomSeeds import (
    KAtomLists,
    KAtomWords,
)
from convert.adapters.solidworks.Archive.Construction.Nodes.InitFeatureMut import (
    InitFeatureMut,
)
from convert.adapters.solidworks.Archive.Construction.Nodes.PersistentIds import (
    PersistentIds,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakePartHeaders import (
    MakePartHeaders,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Construction.System.PartSystem import (
    PartSystem,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import (
    FieldInt,
    ReadNodeName,
)


# the axis must register before its ordered plane selections read the completed model and configuration counters
def MakeHingeMut(
    SystemValue: PartSystem,
    Settings: PartBuildInput,
    Allocator: PersistentIds,
    NameValue: str,
    BoundsValue: tuple[tuple[float, float, float], tuple[float, float, float]],
) -> tuple[ArchiveNode, tuple[ArchiveNode, ArchiveNode, ArchiveNode]]:
    (Config,) = SystemValue.ConfigValues
    Planes = SystemValue.SystemValues.PlaneValues
    if (
        SystemValue.ManagerValue.FieldsValue.get("f360") is not Config
        or Settings.SystemValue.OriginAxis != "z"
        or any(
            Allocator.Allocations.get((Owner, "f08"))
            != FieldInt(Owner.FieldsValue, "f08")
            for Owner in (SystemValue.RootValue, *Planes.values())
        )
    ):
        raise ValueError(
            "finite hinge requires the active Front stock and its own allocator"
        )
    if (
        type(NameValue) is not str
        or not NameValue.strip()
        or not NameValue.isprintable()
        or any(
            ReadNodeName(Entry).casefold() == NameValue.casefold()
            for Entry in SystemValue.FeatureValues
        )
    ):
        raise ValueError("finite hinge requires a distinct printable name")
    Start, Finish = PutHingeViews(SystemValue, BoundsValue)
    Feature = ArchiveNode(RuntimeClass("moRefAxis_c", 1), {})
    InitFeatureMut(
        Feature, NameValue, SystemValue.RootValue, Settings.TargetValue, Allocator
    )
    SetCfgStampMut(Config, Allocator)
    Headers = MakePartHeaders(SystemValue, Settings, Allocator)
    AxisData = ArchiveNode(
        RuntimeClass("moPlaneInterAxisData_c", 1),
        {
            "f18": MakePoint(ZValue=Start),
            "f30": MakePoint(ZValue=Finish),
            "f08": Start,
            "f10": -Finish,
            "f50": MakePoint(ZValue=-1.0),
            "f68": MakePoint(),
            "f80": MakeHingePick(SystemValue, Planes["y"], "y", Headers),
            "f88": MakeHingePick(SystemValue, Planes["x"], "x", Headers),
        },
    )
    Feature.FieldsValue.update(dict.fromkeys(KAtomWords, 0))
    Feature.FieldsValue.update({Label: [] for Label in KAtomLists})
    Feature.FieldsValue.update(
        f35c=0,
        f368={"n": 0, "items": []},
        f388={"n": 0, "items": []},
        f538=None,
        f4a0=1,
        f6c0=MakePoint(ZValue=Start),
        f6dc=4,
        f6e0=0,
        f6e8=None,
        f6f0=0,
        f700=AxisData,
    )
    return Feature, Headers
