from convert.adapters.solidworks.Archive.Construction.Dimensions.DimensionGraph import (
    DimensionGraph,
)
from convert.adapters.solidworks.Archive.Construction.Dimensions.MakeObList import (
    MakeObList,
)
from convert.adapters.solidworks.Archive.Construction.Nodes.PersistentIds import (
    PersistentIds,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Construction.Profile.ProfileGraph import (
    ProfileGraph,
)
from convert.adapters.solidworks.Archive.Construction.Revolves.Feature.MakeRevAngleMut import (
    MakeRevAngleMut,
)
from convert.adapters.solidworks.Archive.Construction.Revolves.Feature.MakeRevAxisRef import (
    MakeRevAxisRef,
)
from convert.adapters.solidworks.Archive.Construction.Revolves.Feature.MakeRevEnd import (
    MakeRevEnd,
)
from convert.adapters.solidworks.Archive.Construction.Revolves.Feature.MakeRevNodeMut import (
    MakeRevNodeMut,
)
from convert.adapters.solidworks.Archive.Construction.Revolves.Neutral.RevolvePlan import (
    RevolvePlan,
)
from convert.adapters.solidworks.Archive.Construction.System.PartSystem import (
    PartSystem,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass


# the ordinary boss must bind one actual profile selected construction axis and active angular end in the same fresh model
def MakeRevFeatMut(
    SystemValue: PartSystem,
    ProfileValue: ProfileGraph,
    AxisValue: ArchiveNode,
    InputValue: PartBuildInput,
    PlanValue: RevolvePlan,
    Allocator: PersistentIds,
) -> tuple[ArchiveNode, ArchiveNode, ArchiveNode, DimensionGraph]:
    FeatureValue = MakeRevNodeMut(
        PlanValue.FeatureName, SystemValue.RootValue, InputValue.TargetValue, Allocator
    )
    Reference = MakeRevAxisRef(SystemValue, ProfileValue, AxisValue, PlanValue)
    AngleValue = MakeRevAngleMut(FeatureValue, InputValue, PlanValue, Allocator)
    EndValue = MakeRevEnd(FeatureValue, AngleValue)
    FeatureValue.FieldsValue.update(
        {
            "f60": {
                "list": MakeObList(ProfileValue.ProfileValue),
                "tail": 0,
            },
            "f808": None,
            "f824": int(PlanValue.IsReverse),
            "f810": None,
            "f820": 0,
            "f818": ArchiveNode(RuntimeClass("suObList", 1), MakeObList()),
            "f828": 3,
            "f870": 1,
            "f830": Reference,
            "f8d8": EndValue,
            "f8e8": 0,
        }
    )
    return FeatureValue, Reference, EndValue, AngleValue
