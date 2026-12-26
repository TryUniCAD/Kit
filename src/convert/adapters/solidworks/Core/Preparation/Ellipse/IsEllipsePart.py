from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.GeometryConics import EllipseGeometry


# only the actual neutral outline can select the independent ellipse preparation
def IsEllipsePart(DocumentValue: CadDocument) -> bool:
    return len(DocumentValue.sketches) == 1 and any(
        type(Entity.geometry) is EllipseGeometry
        for Entity in DocumentValue.sketches[0].entities
    )
