from collections.abc import Mapping
from dataclasses import dataclass as MakeDataClass

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.Thin.ThinLine import ThinLine
from convert.adapters.solidworks.Core.Thin.WallOwner import WallOwner
from convert.adapters.solidworks.Core.TypedResolved.DepthOwner import DepthOwner
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from interchange.geometry.Models.Transform import Transform


# source intent must keep one coherent operation profile frame and all three independent controls
@MakeDataClass(frozen=True, slots=True)
class ThinSource:
    LinkValue: NativeLink
    FeatureValue: ArchiveNode
    ProfileValue: ArchiveNode
    DepthValue: DepthOwner
    FirstWall: WallOwner
    SecondWall: WallOwner
    FrameValue: Transform
    LineValue: ThinLine
    WallMode: int
    AxialReversed: bool
    RawFields: Mapping[str, object]
