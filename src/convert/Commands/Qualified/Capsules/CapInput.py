from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumGeometry import GeometryKind
from interchange.geometry.Models.GeometryCurves import ArcGeometry, LineGeometry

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
    for Profile in Document.sketches:
        if KCapPoints in Profile.attributes:
            return True
        HasLine = any(
            Entry.kind == GeometryKind.KLine or isinstance(Entry.geometry, LineGeometry)
            for Entry in Profile.entities
        )
        HasArc = any(
            Entry.kind == GeometryKind.KArcGeometry
            or isinstance(Entry.geometry, ArcGeometry)
            for Entry in Profile.entities
        )
        if HasLine and HasArc:
            return True
    return False
