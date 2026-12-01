"""Generate the bounded ordinary annular sgSketch geometry arrays."""

from collections import Counter
from dataclasses import dataclass, field
from math import dist, isfinite
from struct import pack

from LocalPoint import WritePointPose
from SketchMember import WriteMemberEnd, WriteMemberOpen
from SketchMemberStyle import COLOR_STATUS_TYPE, Weight, initial_display_state
from convert.adapters.solidworks.Config.RootLayout import KConfigGen
from convert.adapters.solidworks.Container.Archive import EncodeNull

ARC_HANDLE = "sgArcHandle"


@dataclass(frozen=True, eq=False)
class AnnularArc:
    center_m: tuple[float, float]
    seam_m: tuple[float, float]

    @property
    def radius_m(self):
        return dist(self.center_m, self.seam_m)


@dataclass(frozen=True)
class AnnularGeometry:
    center_m: tuple[float, float]
    outer_radius_m: float
    inner_radius_m: float
    arcs: tuple[AnnularArc, AnnularArc] = field(init=False, repr=False, compare=False)

    def __post_init__(self):
        if type(self.center_m) is not tuple or len(self.center_m) != 2:
            raise ValueError("the shared centre must be one 2D point")
        for value in (*self.center_m, self.outer_radius_m, self.inner_radius_m):
            if type(value) not in (int, float) or not isfinite(value):
                raise ValueError("annular geometry requires finite real metre coordinates")
        if not 0 < self.inner_radius_m < self.outer_radius_m:
            raise ValueError("annular geometry requires strictly nested positive radii")
        center_x, center_y = self.center_m
        outer_x, inner_x = center_x + self.outer_radius_m, center_x + self.inner_radius_m
        if not isfinite(outer_x) or not center_x < inner_x < outer_x:
            raise ValueError("ordinary +X seam points cannot distinguish these radii")
        object.__setattr__(self, "arcs", (
            AnnularArc(self.center_m, (outer_x, center_y)),
            AnnularArc(self.center_m, (inner_x, center_y)),
        ))


def write_point(writer, position, creation_id, roles, center_roles, arc_slot):
    fixed_center = arc_slot is None
    display = COLOR_STATUS_TYPE.pack(4, 2, 1) if fixed_center else initial_display_state()
    WriteMemberOpen(writer, 0, 0, creation_id, int(fixed_center), display, Weight.THIN)
    writer.raw(EncodeNull())
    WritePointPose(writer, position, 0x1E, 0 if fixed_center else 2, roles)
    if fixed_center:
        writer.raw(EncodeNull())
    else:
        writer.begin_object(ARC_HANDLE, 1)
        writer.raw(pack("<H2i", arc_slot, -1, 0))
    writer.raw(EncodeNull())
    writer.raw(pack("<Hi4d2H", center_roles, -2, 0.0, 0.0, 0.0, 0.0, 0, 0))


def write_arc(writer, arc_slot, start, end, center):
    identifier = arc_slot + 1
    WriteMemberOpen(writer, 0, identifier, identifier, 1, COLOR_STATUS_TYPE.pack(4, 2, 1), Weight.NORMAL)
    writer.raw(EncodeNull())
    WriteMemberEnd(writer, 4)
    writer.raw(pack("<4HdiH4i", start, end, 1, 0, -1.0, 1, center, -2, -2, -2, -2))


def write_annular_geometry(writer, generation, geometry):
    """Write from the point count to the first value-dimension collection."""
    if generation != KConfigGen or type(geometry) is not AnnularGeometry:
        raise ValueError("expected ordinary version-19000 annular sketch geometry")
    arc_class = writer.classes.get(ARC_HANDLE)
    if not 1 <= writer.next_index <= 0x7FFC or (
        arc_class is not None and not 1 <= arc_class < writer.next_index
    ):
        raise ValueError("annular arc handles require a valid compact archive allocation")

    arc_slots = ((1, 1, 0), (2, 2, 0))
    permanence_order = tuple(slot for arc in arc_slots for slot in arc)
    creation_ids = {slot: index for index, slot in enumerate(dict.fromkeys(permanence_order), 1)}
    roles = Counter(permanence_order)
    centers = Counter(center for _, _, center in arc_slots)
    marker_owner = {start: index for index, (start, _, _) in enumerate(arc_slots)}
    points = (geometry.center_m, *(arc.seam_m for arc in geometry.arcs))

    writer.i32(len(points))
    for slot, position in enumerate(points):
        write_point(writer, position, creation_ids[slot], roles[slot], centers[slot], marker_owner.get(slot))
    writer.raw(pack("<4i", 0, 0, 0, len(arc_slots)))
    for index, arc in enumerate(arc_slots):
        write_arc(writer, index, *arc)
    writer.zeros(8 * 4)
