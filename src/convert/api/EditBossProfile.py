from dataclasses import replace as ReplaceValue

from convert.Commands.Qualified.Conics.BindProfile import BindProfile
from convert.Commands.Qualified.Conics.ProfileBaseline import OriginalProfile
from convert.Commands.Qualified.Conics.ReadProfile import KOriginalProfile, ReadProfile
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.GeometryConics import EllipseGeometry
from interchange.geometry.Models.GeometryCurves import CircleGeometry


# successive edits must retain the first source profile until the original sketch geometry and convention return
def EditBossProfile(
    Document: CadDocument,
    Geometry: CircleGeometry | EllipseGeometry,
    *,
    Diameter: bool | None = None,
) -> CadDocument:
    Original = OriginalProfile(Document, ReadProfile(Document))
    Changed = BindProfile(Document, Geometry, Diameter)
    Current = ReadProfile(Changed)
    Metadata = dict(Document.metadata)
    if Current == Original:
        _ = Metadata.pop(KOriginalProfile, None)
    else:
        Metadata[KOriginalProfile] = FreezeMapping(Original)
    return ReplaceValue(Changed, metadata=FreezeMapping(Metadata))
