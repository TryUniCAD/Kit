from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Core.Preparation.Readback.ColdPartDoc import (
    ColdPartDoc,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ReadColdBoss import (
    ReadColdBoss,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ReadColdCircle import (
    ReadColdCircle,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ReadColdDims import (
    ReadColdDims,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ReadColdEllip import (
    ReadColdEllip,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ReadColdSketch import (
    ReadColdSketch,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Records.RecordParameter import Parameter


# one profile and one boss share ownership checks whatever outline the profile carries
def ReadColdPlain(Document: CadDocument, NameValue: str) -> CadDocument:
    if len(Document.sketches) != 1 or len(Document.bodies) != 1:
        raise ValueError(
            "SOLIDWORKS cold readback requires one ordinary body and profile"
        )
    (Sketch,), (BodyValue,) = Document.sketches, Document.bodies
    Owners = tuple(
        ItemValue
        for ItemValue in Document.feature_timeline
        if ItemValue.id == BodyValue.final_feature_id
    )
    if len(Owners) != 1 or Owners[0].sketch_id != Sketch.id:
        raise ValueError(
            "SOLIDWORKS cold readback lacks an exact feature and datum owner"
        )
    (Owner,) = Owners
    SketchLinks = tuple(
        ItemValue.id
        for ItemValue in Document.feature_timeline
        if ItemValue.id in Owner.input_feature_ids and ItemValue.sketch_id == Sketch.id
    )
    if len(SketchLinks) != 1 or Owner.input_feature_ids != SketchLinks:
        raise ValueError("SOLIDWORKS cold boss requires its owned sketch dependency")
    Drivers = tuple(
        Parameter for Parameter in Document.parameters if Parameter.owner_id == Owner.id
    )
    Others = tuple(
        Parameter for Parameter in Document.parameters if Parameter not in Drivers
    )
    if len(Drivers) != 1:
        raise ValueError("SOLIDWORKS cold boss requires its exact typed D1")
    Feature, Depth = ReadColdBoss(Owner, Drivers[0])
    Sizes: tuple[Parameter, ...] = ()
    if len(Others) == 2:
        Profile, Sizes = ReadColdDims(Sketch, Others)
    elif Others:
        Profile, Radial = ReadColdCircle(Sketch, Others)
        Sizes = (Radial,)
    elif Sketch.attributes.get("typed_curve") == "ellipse":
        Profile = ReadColdEllip(Sketch)
    else:
        Profile = ReadColdSketch(Sketch)
    return ColdPartDoc(
        Document,
        NameValue,
        (Depth, *Sizes),
        (Profile,),
        (Feature,),
        (ReplaceValue(BodyValue, name=Feature.name),),
    )
