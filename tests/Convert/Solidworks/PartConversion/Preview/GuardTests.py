from dataclasses import replace as ReplaceValue

from pytest import raises as ExpectError

from convert import open_document as OpenDocument
from convert.api.EditPartSizes import EditPartSizes
from convert.api.PreviewPart import PreviewPart
from convert.Commands.Qualified.ProjectPartJson import KPartSizes
from tests.Convert.Solidworks.PartConversion.BlockSolids.MakeBlockInput import (
    MakeBlockInput,
)
from tests.Convert.Solidworks.PartConversion.Preview.ReadPreview import ReadEditable
from tests.Convert.Solidworks.PartConversion.PrismSurface.MakePrismInput import (
    MakePrismInput,
)


# a valid edited shape cannot stand in for proof of its source archive or complete original projection
def TestSourceProof() -> None:
    Payload, Options, _ = MakePrismInput("Step", True)
    Document = ReadEditable(Payload, Options)
    (Driver,) = Document.parameters
    Edited = EditPartSizes(Document, {Driver.id: 14.5})
    Forged = ReplaceValue(Edited.source, sha256="0" * 64)
    Changed = {**Edited.metadata, KPartSizes: {Driver.id: 14.5}}
    Extra = {**Edited.metadata, "unverified": True}
    for Invalid in (
        ReplaceValue(Edited, source=Forged),
        ReplaceValue(Edited, metadata=Changed),
        ReplaceValue(Edited, metadata=Extra),
        OpenDocument(Payload, source_format="solidworks.sldprt"),
    ):
        Before = Invalid.to_json()
        with ExpectError(ValueError):
            _ = PreviewPart(Invalid)
        assert Invalid.to_json() == Before


# restoring the original width must never hide an unchanged depth inside the edited feature
def TestStaleDepth() -> None:
    Payload, _, Options = MakeBlockInput(False, 0)
    Linked = ReadEditable(Payload, Options)
    WidthId, _ = Linked.sketches[0].parameter_ids
    Wider = EditPartSizes(Linked, {WidthId: 47.875})
    Stale = ReplaceValue(
        Wider,
        parameters=tuple(
            Previous if Previous.expression is not None else Current
            for Previous, Current in zip(
                Linked.parameters, Wider.parameters, strict=True
            )
        ),
        feature_timeline=Linked.feature_timeline,
    )
    with ExpectError(ValueError):
        _ = PreviewPart(Stale)
