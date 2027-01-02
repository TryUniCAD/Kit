from convert.adapters.solidworks.Archive.Construction.Capsules.CheckCapRing import (
    CheckCapRing,
)
from convert.adapters.solidworks.Archive.Construction.Capsules.Neutral.CapsulePlan import (
    CapsulePlan,
)
from convert.adapters.solidworks.Archive.Construction.Capsules.Sketch.MakeCapsule import (
    MakeCapsule,
)
from convert.adapters.solidworks.Archive.Construction.Nodes.PersistentIds import (
    PersistentIds,
)
from convert.adapters.solidworks.Archive.Construction.Part.FinishBlindMut import (
    FinishBlindMut,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakePartBaseMut import (
    MakePartBaseMut,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartCandidate import (
    PartCandidate,
)
from convert.adapters.solidworks.Archive.Construction.Profile.BeginProfileMut import (
    BeginProfileMut,
)
from convert.adapters.solidworks.Archive.Construction.Profile.MakeProfileData import (
    MakeProfileData,
)
from convert.adapters.solidworks.Archive.Construction.Profile.ProfileGraph import (
    ProfileGraph,
)


# a free capsule sketch owns no dimension rows and feeds its ordered boundary to one depth driven boss
def MakeCapPart(PlanValue: CapsulePlan, InputValue: PartBuildInput) -> PartCandidate:
    Allocator = PersistentIds()
    SystemValue = MakePartBaseMut(InputValue, PlanValue, Allocator)
    NodeValue, Reference, Frame = BeginProfileMut(
        PlanValue.SketchName,
        SystemValue.RootValue,
        SystemValue.SystemValues.PlaneValues[PlanValue.AxisValue],
        PlanValue.AxisValue,
        InputValue.TargetValue,
        Allocator,
    )
    Geometry = MakeCapsule(PlanValue.PointValues, NodeValue)
    CheckCapRing(Geometry)
    NodeValue.FieldsValue.update(
        MakeProfileData(Geometry.SketchValue, Reference, Frame)
    )
    Profile = ProfileGraph(NodeValue, Geometry, Reference, Frame)
    return FinishBlindMut(SystemValue, Profile, InputValue, PlanValue, Allocator)
