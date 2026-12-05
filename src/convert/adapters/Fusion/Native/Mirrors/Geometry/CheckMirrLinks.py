from convert.Formats.Fusion.BrepCodec.Journal.Planar.RequireLive import RequireLive
from convert.adapters.Fusion.Native.Rectangle.RectGeometry import RectGeometry
from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable

from convert.adapters.Fusion.Native.Mirrors.Geometry.ReadMirrSlots import ReadMirrSlots
from convert.adapters.Fusion.Native.Mirrors.Geometry.CheckMirrAttrs import (
    CheckMirrAttrs,
)
from convert.adapters.Fusion.Native.SignedPrism.CheckSignedTags import (
    SelectedCurves,
    CheckEdgeTags,
)
from convert.Formats.Fusion.BrepCodec.Journal.Attributes.SketchAttrib import (
    SketchAttrib,
)
from convert.Formats.Fusion.BrepCodec.Journal.Geometry.BodyNode import BodyNode
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorSpace import SpaceVector


# complete current solids preserve their own source curve links without sharing topology or hiding unowned records
def CheckMirrLinks(
    Table: LiveTable, Shape: RectGeometry, Height: float, Handles: tuple[int, int]
) -> None:
    Roots = tuple(
        SlotRef
        for SlotRef in Table.LiveSlots
        if isinstance(Table.Entities[SlotRef], BodyNode)
    )
    Roles = tuple(ReadMirrSlots(Table, RootRef) for RootRef in Roots)
    if (
        len(Roles) != 2
        or Roles[0].intersection(Roles[1])
        or set().union({0}, *Roles) != set(Table.LiveSlots)
    ):
        raise ValueError(
            "Mirror current solids do not own every live record independently"
        )
    CheckMirrAttrs(Table)
    for RootRef, RoleSlots in zip(Roots, Roles, strict=True):
        Excluded = frozenset(
            SlotRef
            for SlotRef in Table.LiveSlots
            if isinstance(Table.Entities[SlotRef], SketchAttrib)
            and SlotRef not in RoleSlots
        )
        BodyValue = RequireLive(Table, RootRef, BodyNode)
        Frame = (
            None
            if BodyValue.Prefix.EntityTag == Handles[0]
            else Transform(x_axis=SpaceVector(-1, 0, 0))
        )
        CheckEdgeTags(
            Table,
            SelectedCurves(Shape),
            Height,
            2,
            FrameValue=Frame,
            SectionIds=Excluded,
        )
