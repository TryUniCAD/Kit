from interchange.Enums.EnumBase import WireEnum
from interchange.Enums.FeatAliases import BindFeatMut, FeatAliases


# feature categories provide exhaustive portable dispatch without erasing native extensions
class FeatureKind(FeatAliases, WireEnum):
    EXTRUSION = "extrusion"
    REVOLUTION = "revolution"
    SWEEP = "sweep"
    LOFT = "loft"
    HOLE = "hole"
    HELIX = "helix"
    FILLET = "fillet"
    CHAMFER = "chamfer"
    SHELL = "shell"
    DRAFT = "draft"
    PATTERN = "pattern"
    MIRROR = "mirror"
    SCALE = "scale"
    MOVE = "move"
    OFFSET = "offset"
    PRIMITIVE = "primitive"
    SURFACE = "surface"
    REFINE = "refine"
    REVERSE = "reverse"
    BOOLEAN = "boolean"
    IMPORTED = "imported"
    REFERENCE = "reference"
    NATIVE = "native"


BindFeatMut(FeatureKind)


# boolean operations preserve constructive intent between feature history implementations
class BooleanOp(WireEnum):
    CREATE = "create"
    JOIN = "join"
    CUT = "cut"
    INTERSECT = "intersect"
    KCreate = "create"
    KJoin = "join"
    KCutOperation = "cut"
    KIntersect = "intersect"
