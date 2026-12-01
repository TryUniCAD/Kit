from convert.adapters.Fusion.Authoring.SpanAdmission.CheckSpanShape import (
    CheckSpanShape,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind
from interchange.Features.FeatureDistExt import DistanceExtrude
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.Transform import KAxisZ


# rebuilding both history records verifies direction and operation and ownership links
def CheckSpanSteps(Document: CadDocument, Native: bool) -> None:
    SketchValue = Document.sketches[0]
    SketchStep, Extrusion = Document.feature_timeline
    Along, Taper, Against, Second = Document.parameters
    Expected = (
        FeatureStep(
            SketchStep.id,
            SketchValue.name,
            FeatureKind.KReference,
            0,
            sketch_id=SketchValue.id,
        ),
        FeatureStep(
            Extrusion.id,
            Extrusion.name,
            FeatureKind.KExtrusion,
            1,
            (SketchStep.id,),
            SketchValue.id,
            (Along.id, Taper.id, Against.id, Second.id),
            BooleanOp.KCreate,
            DistanceExtrude(
                Along.id,
                KAxisZ,
                SideMode="two_sided",
                AgainstParameterId=Against.id,
                TaperParameterId=Taper.id,
                SecondTaperId=Second.id,
            ),
            OutputBodyIds=() if Native else (Document.bodies[0].id,),
        ),
    )
    CheckSpanShape(Document.feature_timeline, Expected, "ordered feature history")
