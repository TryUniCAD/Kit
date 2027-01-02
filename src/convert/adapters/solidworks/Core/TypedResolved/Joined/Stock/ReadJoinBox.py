from math import isfinite as IsFinite

from convert.adapters.solidworks.Archive.Construction.ThroughAll.ThroughStock import (
    ThroughStock,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.TypedResolved.DepthOwner import DepthOwner
from convert.adapters.solidworks.Core.TypedResolved.Joined.Stock.ReadJoinCorners import (
    ReadJoinCorners,
)
from convert.adapters.solidworks.Core.TypedResolved.Joined.Stock.ReadJoinLoop import (
    ReadJoinLoop,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName


# persistent owner identities separate the two local depth names and distinguish historical stock from the final body
def ReadJoinBox(
    Linked: NativeLink,
    NameValue: str,
    Plane: ArchiveNode,
    Profile: ArchiveNode,
    Feature: ArchiveNode,
    Driver: DepthOwner,
    *,
    IsPlate: bool,
) -> ThroughStock:
    Corners = ReadJoinCorners(ReadJoinLoop(Linked, Profile))
    Depth = RequireScalar(Driver.DepthValue.native_value)
    Width = Corners[2][0] - Corners[0][0]
    Height = Corners[2][1] - Corners[0][1]
    if not all(IsFinite(Extent) and Extent > 1e-7 for Extent in (Depth, Width, Height)):
        raise ValueError("joined boss requires finite positive extents")
    NativeId = NativeNodeId(Feature)
    FeatureId = f"sldprt:feature:{NativeId}"
    return ThroughStock(
        NameValue,
        "Default",
        ReadNativeName(Plane),
        f"sldprt:sketch:{NativeNodeId(Profile)}",
        ReadNativeName(Profile),
        FeatureId,
        ReadNativeName(Feature),
        f"sldprt:parameter:{NativeId}:D1",
        f"{FeatureId}:historical-stock" if IsPlate else "sldprt:body:1",
        Corners,
        Depth,
        Width,
        Height,
        "z",
    )
