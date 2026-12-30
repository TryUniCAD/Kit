from collections.abc import Mapping
from dataclasses import replace as ReplaceValue
from typing import cast as CastValue

from convert.Commands.Qualified.ReadPartSizes import ReadPartSizes
from convert.Commands.Qualified.SizeSketch import SizeSketch
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Features.FeatureKinds import ChamferFeature, ShellFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.Selection import Selection
from interchange.Records.RecordParameter import Parameter, ParameterValue


# the only admitted equation halves its driver so an edit must keep that relation true
def SizeParameter(Driver: Parameter, Sizes: Mapping[str, float]) -> Parameter:
    Relation = Driver.expression
    if Relation is None:
        Length = Sizes[Driver.id]
    elif len(Relation.parameter_ids) == 1 and Relation.source.endswith(" / 2"):
        Length = Sizes[Relation.parameter_ids[0]] / 2
    else:
        raise ValueError("Measured part JSON has an unsupported equation")
    return ReplaceValue(Driver, value=ReplaceValue(Driver.value, value=Length))


# a feature repeats its driver values and both copies must describe the same edit
def SizeFeature(
    Feature: FeatureStep,
    Before: Mapping[str, Parameter],
    After: Mapping[str, Parameter],
) -> FeatureStep:
    Definition = Feature.definition
    Prior = tuple(Before[Value].value for Value in Feature.parameter_ids)
    Wanted = tuple(After[Value].value.value for Value in Feature.parameter_ids)
    Current: tuple[ParameterValue | None, ...]
    if type(Definition) is ExtrudeFeature and len(Prior) == 1:
        Current = (Definition.length,)
    elif type(Definition) is ShellFeature and len(Prior) == 1:
        Current = (Definition.thickness,)
    elif type(Definition) is ChamferFeature and len(Prior) in (1, 2):
        Current = (Definition.distance, Definition.second_distance)[: len(Prior)]
    elif not Prior:
        return Feature
    else:
        raise ValueError("Measured part JSON has an unsupported dimension owner")
    if Current != Prior:
        raise ValueError(
            "Measured part JSON requires matching positive millimetre lengths"
        )
    Lengths = tuple(
        ReplaceValue(Length, value=Value)
        for Length, Value in zip(Current, Wanted, strict=True)
        if Length is not None
    )
    Changed: ExtrudeFeature | ShellFeature | ChamferFeature
    if type(Definition) is ExtrudeFeature:
        Changed = ReplaceValue(Definition, length=Lengths[0])
    elif type(Definition) is ShellFeature:
        Changed = ReplaceValue(Definition, thickness=Lengths[0])
    else:
        Changed = ReplaceValue(
            CastValue(ChamferFeature, Definition),
            distance=Lengths[0],
            second_distance=Lengths[1] if len(Lengths) == 2 else None,
        )
    return ReplaceValue(Feature, definition=Changed)


# a pick lies on the stock depth or at its middle so it must follow a depth edit
def SizePick(
    PickValue: Selection,
    Owners: Mapping[str, FeatureStep],
    Before: Mapping[str, Parameter],
    After: Mapping[str, Parameter],
) -> Selection:
    Point = PickValue.point
    if Point is None:
        return PickValue
    (DepthId,) = Owners[PickValue.path[0].entity_id].parameter_ids
    Prior, Wanted = float(Before[DepthId].value.value), float(
        After[DepthId].value.value
    )
    Stations = {0.0: 0.0, Prior / 2: Wanted / 2, Prior: Wanted}
    if Point.z not in Stations:
        raise ValueError("Measured part JSON pick does not follow its stock depth")
    return ReplaceValue(PickValue, point=ReplaceValue(Point, z=Stations[Point.z]))


# one edit reaches every copy of a dimension so regeneration sees a single consistent model
def SetPartSizes(Document: CadDocument, Sizes: Mapping[str, float]) -> CadDocument:
    if set(Sizes) != set(ReadPartSizes(Document)):
        raise ValueError("Measured part JSON driving dimensions do not match its part")
    Before = {Driver.id: Driver for Driver in Document.parameters}
    After = {Driver.id: SizeParameter(Driver, Sizes) for Driver in Document.parameters}
    Owners = {Feature.id: Feature for Feature in Document.feature_timeline}
    return ReplaceValue(
        Document,
        parameters=tuple(After.values()),
        sketches=tuple(
            SizeSketch(
                Profile,
                *(
                    {
                        Driver.id: float(Driver.value.value)
                        for Driver in Drivers.values()
                    }
                    for Drivers in (Before, After)
                ),
            )
            for Profile in Document.sketches
        ),
        selections=tuple(
            SizePick(PickValue, Owners, Before, After)
            for PickValue in Document.selections
        ),
        feature_timeline=tuple(
            SizeFeature(Feature, Before, After) for Feature in Document.feature_timeline
        ),
    )
