from dataclasses import replace as ReplaceValue
from io import BytesIO

from convert import open_document as OpenDocument
from convert.adapters.solidworks.Archive.Construction.Revolves.Part.MakeRevPart import (
    MakeRevPart,
)
from convert.adapters.solidworks.Core.Preparation.Revolve.RevPrepInput import (
    RevPrepInput,
)
from interchange.Features.FeatureAngleRev import AngularRevolve
from tests.Convert.Solidworks.SharedRevolve.ReadRevCase import ReadRevCase


# a matching sketch and feature without the specific creation event must retain the ordinary design reader
def TestRevHistory() -> None:
    Source, Epoch, Options = ReadRevCase("Right")
    Recipe = RevPrepInput(Source, BytesIO(), Epoch, Options)
    Record = "Independent Kit history contrast"
    Contrast = ReplaceValue(
        Recipe,
        HeaderValue=ReplaceValue(Recipe.HeaderValue, CommentText=Record),
        HistoryValue=ReplaceValue(Recipe.HistoryValue, CommentText=Record),
    )
    Payload = MakeRevPart(Source, Contrast).BytesValue
    Readback = OpenDocument(
        Payload, source_format="solidworks.sldprt", include_brep=False
    )
    assert Readback.metadata["solidworks_source_bytes"] == Payload
    assert Readback.sketches and Readback.feature_timeline
    assert not any(
        isinstance(Entry.definition, AngularRevolve)
        for Entry in Readback.feature_timeline
    )
