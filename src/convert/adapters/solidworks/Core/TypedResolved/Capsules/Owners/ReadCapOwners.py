from convert.adapters.solidworks.Archive.Construction.Capsules.Neutral.ReadCapArcs import (
    ReadCapArcs,
)
from convert.adapters.solidworks.Core.TypedResolved.Capsules.Owners.CapsuleOwner import (
    CapsuleOwner,
)
from convert.adapters.solidworks.Core.TypedResolved.Capsules.Owners.CheckCapEdges import (
    CheckCapEdges,
)
from convert.adapters.solidworks.Core.TypedResolved.Capsules.Owners.CheckCapSketch import (
    CheckCapSketch,
)
from convert.adapters.solidworks.Core.TypedResolved.Capsules.Owners.ReadCapFeatures import (
    ReadCapFeatures,
)
from convert.adapters.solidworks.Core.TypedResolved.Capsules.Owners.ReadCapPlane import (
    ReadCapPlane,
)
from convert.adapters.solidworks.Core.TypedResolved.Capsules.Owners.ReadCapPoints import (
    ReadCapPoints,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.CheckOffBoss import (
    CheckOffBoss,
)
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.CheckOffDrivers import (
    CheckOffDrive,
)
from convert.adapters.solidworks.Core.TypedResolved.ReadExtrude import ReadExtrude
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# both design and geometry projections need the same proven capsule and single forward depth owner
def ReadCapOwners(Linked: NativeLink) -> CapsuleOwner:
    Features = ReadCapFeatures(Linked)
    Origin, Profile, Extrusion = tuple(Features.values())[-3:]
    Plane, Frame, AxisValue = ReadCapPlane(
        Linked.ConfigValue.RootValue, Features, Origin, Profile
    )
    BossValue = ReadExtrude(Linked, Extrusion, Features)
    CheckOffBoss(BossValue, Profile)
    BossId = NativeNodeId(Extrusion)
    if (
        NativeNodeId(Origin) + 1 != NativeNodeId(Profile)
        or NativeNodeId(Profile) + 1 != BossId
    ):
        raise ValueError("capsule profile must directly precede its own extrusion")
    CheckOffDrive(BossValue.DepthValue, BossId + 1)
    Sketch = RequireNative(Profile.FieldsValue.get("pd_f80"), "sgSketch")
    CheckCapSketch(Sketch)
    CheckCapEdges(Sketch)
    Points = ReadCapPoints(Sketch)
    Radius, Start = ReadCapArcs(Points)
    return CapsuleOwner(BossValue, Plane, Frame, AxisValue, Points, Radius, Start)
