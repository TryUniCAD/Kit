from collections.abc import Mapping
from dataclasses import replace as ReplaceValue
from typing import cast as CastValue

from convert.Commands.Qualified.Ring.SetRingRadii import SetRingRadii
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureExtrude import ExtrudeFeature


# simultaneous radius changes may cross the old boundaries and must reach their owners before validation
def SetRingSizes(Document: CadDocument, Lengths: Mapping[str, float]) -> CadDocument:
    if not isinstance(CastValue(object, Lengths), Mapping):
        raise ValueError("ring edits require a mapping of driver ids to millimetres")
    (Profile,) = Document.sketches
    (Feature,) = Document.feature_timeline
    (DepthId,) = Feature.parameter_ids
    Definition = Feature.definition
    if not isinstance(Definition, ExtrudeFeature):
        raise ValueError("ring edits require one extrusion")
    Values = {Driver.id: Driver.value for Driver in Document.parameters}
    Changes: dict[str, float] = {}
    for Identity, Length in Lengths.items():
        if type(Identity) is not str or Identity not in Values:
            raise ValueError("unknown ring driver id")
        try:
            Number = RequireScalar(Length)
        except (TypeError, ValueError, OverflowError) as Error:
            raise ValueError("ring lengths must be finite numbers") from Error
        if Number <= 0.0:
            raise ValueError("ring lengths must be positive")
        Changes[Identity] = Number
        Values[Identity] = ReplaceValue(Values[Identity], value=Number)
    BlindBoss = ReplaceValue(Definition, length=Values[DepthId])
    return ReplaceValue(
        Document,
        parameters=tuple(
            ReplaceValue(Driver, value=Values[Driver.id])
            for Driver in Document.parameters
        ),
        sketches=(SetRingRadii(Profile, Changes),),
        feature_timeline=(ReplaceValue(Feature, definition=BlindBoss),),
    )
