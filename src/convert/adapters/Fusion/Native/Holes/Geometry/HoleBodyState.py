from dataclasses import dataclass as MakeDataClass

from convert.Formats.Fusion.BrepCodec.Journal.Planar.LiveTable import LiveTable


# checked topology identities keep historical records distinct from final geometric ownership
@MakeDataClass(frozen=True, slots=True)
class HoleBodyState:
    Table: LiveTable
    BodyRef: int
    FaceRefs: tuple[int, ...]
    LoopRefs: tuple[int, ...]
    UseRefs: tuple[int, ...]
    EdgeRefs: tuple[int, ...]
    VertexRefs: tuple[int, ...]
