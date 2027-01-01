from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumGeometry import GeometryKind

# the original six coordinate pairs need their exact metre precision across public millimetre edits
KCapPoints = "solidworks.capsule_points_m"

# the baseline depth must reproduce its typed metre parameter even if the public display loses one bit
KCapDepth = "solidworks.capsule_depth_m"

# source document units determine the display records independently of the current editing units
KCapUnits = "solidworks.capsule_units"


# a projection with inconsistent capsule metadata must never fall through to the ordinary polygon editor
def HasCapsule(Document: CadDocument) -> bool:
    if any(
        NameValue in Document.metadata
        for NameValue in (KCapPoints, KCapDepth, KCapUnits)
    ):
        return True
    if len(Document.sketches) != 1:
        return False
    (Profile,) = Document.sketches
    LineKind = GeometryKind.KLine
    ArcKind = GeometryKind.KArcGeometry
    return KCapPoints in Profile.attributes or tuple(
        Entry.kind for Entry in Profile.entities
    ) == (LineKind, ArcKind, LineKind, ArcKind)
