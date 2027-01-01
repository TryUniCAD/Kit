from collections.abc import Mapping

from convert.adapters.solidworks.Archive.Construction.Geometry.FrameXform import (
    FrameXform,
)
from convert.adapters.solidworks.Archive.Construction.OffsetPlane.MakeOffsetRef import (
    MakeOffsetRef,
)
from convert.adapters.solidworks.Archive.Construction.OffsetPlane.OffBaseFrame import (
    OffBaseFrame,
)
from convert.adapters.solidworks.Archive.Construction.PlanarMates.ReadDatumFrame import (
    ReadDatumFrame,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import FieldInt
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.OffsetPlanes.CheckOffLink import (
    CheckOffLink,
)
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# the document origin stays on the selected principal plane when the circular profile moves
def ReadOffBase(
    Wrapper: Mapping[str, object],
    RootValue: ArchiveNode,
    OriginValue: ArchiveNode,
    Features: Mapping[int, ArchiveNode],
) -> tuple[ArchiveNode, str]:
    Reference = RequireNative(Wrapper.get("f58"), "moCompRefPlane_c")
    BaseId = FieldInt(NativeRecord(Reference.FieldsValue.get("ff0")), "f00")
    BaseValue = RequireNative(Features.get(BaseId), "moRefPlane_c")
    FrameValue, AxisCode = ReadDatumFrame(BaseValue)
    AxisValue = "xyz"[AxisCode - 1]
    CheckOffLink(Reference, RootValue, BaseValue, AxisCode)
    CheckOffLink(OriginValue.FieldsValue.get("pd_f78"), RootValue, BaseValue, AxisCode)
    if (
        FrameValue != OffBaseFrame(AxisValue)
        or Wrapper != MakeOffsetRef(Reference, BaseValue, FrameValue)
        or OriginValue.FieldsValue.get("pd_ff0") != FrameXform(FrameValue)
    ):
        raise ValueError("offset datum disagrees with its principal support frame")
    return BaseValue, AxisValue
