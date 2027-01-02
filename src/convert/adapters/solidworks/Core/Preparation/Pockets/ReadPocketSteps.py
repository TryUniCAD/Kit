from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.Preparation.OffsetPlane.ReadOffDrive import (
    ReadOffDrive,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import FeatureKind
from interchange.Features.FeatureStep import FeatureStep
from interchange.Records.RecordParameter import Parameter


# each driving dimension must follow its native feature before the neutral sketch replaces its profile step
def ReadPocketSteps(
    Document: CadDocument,
) -> tuple[FeatureStep, FeatureStep, tuple[Parameter, ...]]:
    Outline, Profile = Document.sketches
    Drawing, Stock, Circle, Cutter = (
        Entry
        for Entry in Document.feature_timeline
        if Entry.sketch_id in (Outline.id, Profile.id)
    )
    if (
        not Drawing.order < Stock.order < Circle.order < Cutter.order
        or Stock.input_feature_ids != (Drawing.id,)
        or Cutter.input_feature_ids != (Stock.id, Circle.id)
        or Cutter.attributes.get("direction_code") != 1
        or Drawing.kind != FeatureKind.KReference
        or Circle.kind != FeatureKind.KReference
        or Drawing.sketch_id != Outline.id
        or Circle.sketch_id != Profile.id
        or Drawing.parameter_ids
        or Circle.parameter_ids != Profile.parameter_ids
    ):
        raise ValueError(
            "SOLIDWORKS pocket edits require the ordered stock and circle owners"
        )
    Depth, _ = ReadOffDrive(Document.parameters, Stock, "length")
    CutDepth, _ = ReadOffDrive(Document.parameters, Cutter, "length")
    Drivers = [Depth]
    if Profile.parameter_ids:
        (ModeValue,) = (
            RuleValue.kind
            for RuleValue in Profile.constraints
            if RuleValue.kind in ("radius", "diameter")
        )
        Radial, _ = ReadOffDrive(Document.parameters, Circle, ModeValue)
        Drivers.append(ReplaceValue(Radial, owner_id=Profile.id))
    Drivers.append(CutDepth)
    if len(Drivers) != len(Document.parameters):
        raise ValueError("SOLIDWORKS pocket has unrelated drivers")
    return (
        Stock,
        Cutter,
        tuple(
            ReplaceValue(Driver, attributes=FreezeMapping(), provenance=None)
            for Driver in Drivers
        ),
    )
