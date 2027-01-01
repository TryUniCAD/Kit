from hashlib import sha256 as CalcSha
from io import BytesIO
from pathlib import Path as FilePath

from pytest import raises as ExpectError

from convert import write_document as WriteDocument
from convert.api.EditPartSizes import EditPartSizes
from convert.api.SetDepthLink import SetDepthLink
from interchange.Features.FeatureExtrude import ExtrudeFeature
from tests.Convert.Solidworks.PlainWriting.ColdEquation.MakeDepthCase import (
    MakeDepthCase,
)


# width must drive both copies of the linked depth while release preserves the latest result as an independent size
def TestDepthSizes(TmpPath: FilePath) -> None:
    Model, Values, Before, _ = MakeDepthCase(TmpPath, False)
    WidthId, HeightId = Model.sketches[0].parameter_ids
    (DepthId,) = Model.feature_timeline[0].parameter_ids
    Changed = EditPartSizes(Model, {DepthId: 11.25})
    Linked = SetDepthLink(Changed, True)
    with ExpectError(ValueError, match="independent"):
        _ = EditPartSizes(Linked, {DepthId: 15.0})
    Wider = EditPartSizes(Linked, {WidthId: 47.875})
    Released = SetDepthLink(Wider, False)
    Sized = EditPartSizes(Released, {DepthId: 21.75})
    for Stage, Width, Length in (
        (Linked, 39.125, 19.5625),
        (Wider, 47.875, 23.9375),
        (Released, 47.875, 23.9375),
        (Sized, 47.875, 21.75),
    ):
        Sizes = {Driver.id: Driver.value for Driver in Stage.parameters}
        assert Sizes[WidthId].value == Width and Sizes[HeightId].value == 17.375
        assert Sizes[DepthId].value == Length
        Definition = Stage.feature_timeline[0].definition
        assert (
            type(Definition) is ExtrudeFeature and Definition.length == Sizes[DepthId]
        )
        assert Stage.source == Model.source and Stage.metadata == Model.metadata
    Stream = BytesIO()
    for Pending in (Wider, Sized):
        with ExpectError(ValueError, match="no unique exact native measurement"):
            _ = WriteDocument(
                Pending, Stream, destination_format="solidworks.sldprt", values=Values
            )
        assert not Stream.getvalue()
    Restored = EditPartSizes(Sized, {WidthId: 39.125, DepthId: 19.5625})
    Result = WriteDocument(
        Restored, Stream, destination_format="solidworks.sldprt", values=Values
    )
    assert Result.vendor_loadable and Result.application_usable and not Result.dropped
    assert CalcSha(Stream.getvalue()).hexdigest() == Before
