from convert.adapters.solidworks.Archive.Construction.Part.Neutral.ReadPrincAxis import (
    ReadPrincAxis,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.geometry.Models.Selection import Selection, SelectPathElem
from interchange.geometry.Models.SupportPlane import SupportPlane


# support orientation and display labels must both agree with the principal owners used in the archive
def CheckPrincipal(Plane: SupportPlane, Expected: str, Title: str) -> None:
    if (
        Plane.name != Title
        or ReadPrincAxis(Plane.transform) != Expected
        or Plane.support_selection_id is not None
        or Plane.offset_parameter_id is not None
        or Plane.attributes
        or Plane.provenance is not None
    ):
        raise ValueError("axis stock requires the unmodified principal planes")


# a saved query or an indirect edge selection cannot be replaced by a direct plane reference
def CheckAxisPick(PickValue: Selection, Plane: SupportPlane) -> None:
    Expected = Selection(
        PickValue.id, Plane.name, (SelectPathElem("support_plane", Plane.id),)
    )
    if PickValue != Expected:
        raise ValueError("axis needs an exact local principal plane selection")


# the first owner clips the ordered line so reversing the two supports also changes its direction
def AxisSupports(Document: CadDocument) -> SupportPlane:
    if len(Document.support_planes) != 3 or len(Document.selections) != 2:
        raise ValueError("axis stock needs three principal supports and two selections")
    Front, Upper, Right = Document.support_planes
    CheckPrincipal(Front, "z", "Front Plane")
    CheckPrincipal(Upper, "y", "Top Plane")
    CheckPrincipal(Right, "x", "Right Plane")
    First, Second = Document.selections
    CheckAxisPick(First, Upper)
    CheckAxisPick(Second, Right)
    return Front
