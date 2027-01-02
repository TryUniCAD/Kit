from collections.abc import Mapping

from convert.adapters.solidworks.Core.TypedResolved.Ring.RingSolid import RingSolid
from convert.Commands.Qualified.Ring.CheckRingEdit import CheckRingEdit
from convert.Commands.Qualified.Ring.RingProjection import CurrentRing
from convert.Commands.Qualified.Ring.SetRingSizes import SetRingSizes
from interchange.document.Models.DocumentModel import CadDocument


# design and full reads need the same portable ring without retained archive bytes or solved geometry
def ProjectRing(Document: CadDocument) -> CadDocument:
    Current, _ = CheckRingEdit(Document)
    return Current


# evaluating the final paired radii together permits both to move beyond the original outer wall
def EditRingPart(Document: CadDocument, Lengths: Mapping[str, float]) -> CadDocument:
    if not Lengths:
        raise ValueError("ring edit requires at least one length")
    Edited = SetRingSizes(ProjectRing(Document), Lengths)
    _ = CurrentRing(Edited)
    Edited.assert_valid()
    return Edited


# exact reversal requires proving the original source again after any sequence of length edits
def RestoreRing(Document: CadDocument) -> CadDocument:
    _, Original = CheckRingEdit(Document)
    return Original


# the detached solid uses both updated loops and the blind depth without claiming a native measurement
def PreviewRing(Document: CadDocument) -> CadDocument:
    Preview = RingSolid(CurrentRing(ProjectRing(Document)))
    Preview.assert_valid()
    return Preview
