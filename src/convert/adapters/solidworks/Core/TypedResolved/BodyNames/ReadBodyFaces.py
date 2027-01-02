from collections.abc import Mapping

from convert.adapters.solidworks.Archive.Partition.XmtNode import XmtNode
from convert.adapters.solidworks.Core.TypedResolved.SavedBody.ReadBodyFaces import (
    ReadBodyFaces as ReadSavedFaces,
)


# both sides of the native boundary must belong to the same actual solid
def ReadBodyFaces(
    NodesValue: Mapping[int, XmtNode], BodyValue: XmtNode, FaceCount: int = 6
) -> tuple[int, ...]:
    return ReadSavedFaces(NodesValue, BodyValue, FaceCount)
