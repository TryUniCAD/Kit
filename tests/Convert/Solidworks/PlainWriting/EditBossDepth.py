from dataclasses import replace as ReplaceValue
from pathlib import Path as FilePath

from convert.api.ApiOpen import OpenDocument
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.document.Models.DocumentModel import CadDocument


# independent requests identify the two depths while every other field must come from the newly exported document
def EditBossDepth(Source: FilePath, Before: CadDocument, After: CadDocument) -> None:
    Model = OpenDocument(Source, StrictMode=True)
    Length = After.parameters[0].value
    (Driver,) = Model.parameters
    (Feature,) = Model.feature_timeline
    assert type(Feature.definition) is ExtrudeFeature
    assert Driver.value == Before.parameters[0].value == Feature.definition.length
    assert Driver.value != Length
    assert Model.metadata["solidworks.original_depth_mm"] == Driver.value.value
    Edited = ReplaceValue(
        Model,
        parameters=(ReplaceValue(Driver, value=Length),),
        feature_timeline=(
            ReplaceValue(
                Feature, definition=ReplaceValue(Feature.definition, length=Length)
            ),
        ),
    )
    _ = Source.write_text(Edited.to_json(), encoding="utf-8")
