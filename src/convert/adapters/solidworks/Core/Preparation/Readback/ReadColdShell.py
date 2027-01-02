from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.Preparation.Readback.ColdPartDoc import (
    ColdPartDoc,
)
from convert.adapters.solidworks.Core.Preparation.Readback.FindColdMm import (
    FindColdMm,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ReadColdBoss import (
    ReadColdBoss,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ReadColdSketch import (
    ReadColdSketch,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureKinds import ShellFeature
from interchange.Records.RecordParameter import Parameter


# two reader conversions can show different floats so only the stored metre word decides the wall
def ReadColdWall(Driver: Parameter) -> float:
    Native = Driver.attributes.get("native_value")
    Display = Driver.value.value
    if (
        Driver.attributes.get("native_unit") != "m"
        or Driver.value.unit != "mm"
        or type(Native) is not float
        or type(Display) is not float
    ):
        raise ValueError("SOLIDWORKS cold shell requires its exact typed D1")

    # the shared length rule decides which displayed wall is the stored one
    return FindColdMm(Display, lambda LengthValue: LengthValue * 0.001 == Native)


# the shell keeps its stock its wall driver and the removed cap as editable owners
def ReadColdShell(Document: CadDocument, NameValue: str) -> CadDocument:
    if len(Document.bodies) != 1 or len(Document.sketches) != 1:
        raise ValueError("SOLIDWORKS cold shell requires one body and one profile")
    (BodyValue,), (Original,) = Document.bodies, Document.sketches
    Features = {Feature.id: Feature for Feature in Document.feature_timeline}
    ShellStep = Features[BodyValue.final_feature_id]
    Definition = ShellStep.definition
    if type(Definition) is not ShellFeature or len(ShellStep.input_feature_ids) != 1:
        raise ValueError("SOLIDWORKS cold shell requires its one preceding boss")
    BossValue = Features[ShellStep.input_feature_ids[0]]
    Owned = {Driver.id: Driver for Driver in Document.parameters}
    if (
        len(BossValue.parameter_ids) != 1
        or len(ShellStep.parameter_ids) != 1
        or {*BossValue.parameter_ids, *ShellStep.parameter_ids} != set(Owned)
        or BossValue.sketch_id != Original.id
    ):
        raise ValueError("SOLIDWORKS cold shell requires its actual dimensions")
    BossStep, Depth = ReadColdBoss(BossValue, Owned[BossValue.parameter_ids[0]])
    Driver = Owned[ShellStep.parameter_ids[0]]
    WallMm = ReadColdWall(Driver)
    if Definition.thickness not in (
        ReplaceValue(Driver.value, value=WallMm),
        Driver.value,
    ):
        raise ValueError("SOLIDWORKS cold shell wall disagrees with its driver")
    WallValue = ReplaceValue(Driver.value, value=WallMm)
    return ColdPartDoc(
        Document,
        NameValue,
        (
            Depth,
            ReplaceValue(
                Driver, value=WallValue, attributes=FreezeMapping(), provenance=None
            ),
        ),
        (ReadColdSketch(Original),),
        (
            BossStep,
            ReplaceValue(
                ShellStep,
                order=1,
                definition=ReplaceValue(Definition, thickness=WallValue),
                attributes=FreezeMapping(),
                provenance=None,
            ),
        ),
        (ReplaceValue(BodyValue, name=ShellStep.name),),
        tuple(
            PickValue
            for PickValue in Document.selections
            if PickValue.id in ShellStep.selection_ids
        ),
    )
