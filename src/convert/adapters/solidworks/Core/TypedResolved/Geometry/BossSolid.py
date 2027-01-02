from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Construction.Chamfers.ChmfPlan import ChmfPlan
from convert.adapters.solidworks.Archive.Construction.Part.Equations.SizedPlan import (
    SizedPlan,
)
from convert.adapters.solidworks.Container.Container import (
    SldprtArchive,
    SldprtFormatError,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.BuildBlock import (
    BuildBlock,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Conics.BuildConic import (
    BuildConic,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ProveBoss import ProveBoss
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument


# failed regeneration must preserve the missing payload refusal on strict reads and omit speculative geometry on partial reads
def BossSolid(
    Document: CadDocument, Archive: SldprtArchive, Strict: bool
) -> CadDocument:
    try:
        (BodyValue,) = Document.bodies
        Design, PlanValue = ProveBoss(Document, Archive)
        Model, Summary, Centre = (
            BuildBlock(PlanValue, BodyValue.id)
            if isinstance(PlanValue, (SizedPlan, ChmfPlan))
            else BuildConic(Design)
        )
        if Model.validate(frozenset((BodyValue.id,))):
            raise ValueError("Invalid generated boss body")
    except (IndexError, KeyError, ArithmeticError, TypeError, ValueError) as ErrorInfo:
        if Strict:
            raise SldprtFormatError(
                "SLDPRT contains no readable Parasolid payload"
            ) from ErrorInfo
        return Document
    Attributes = FreezeMapping(
        {
            **BodyValue.attributes,
            "solidworks.body_centroid_mm": (Centre.x, Centre.y, Centre.z),
        }
    )
    Bound = ReplaceValue(BodyValue, topology=Summary, attributes=Attributes)
    return ReplaceValue(Document, bodies=(Bound,), brep=Model)
