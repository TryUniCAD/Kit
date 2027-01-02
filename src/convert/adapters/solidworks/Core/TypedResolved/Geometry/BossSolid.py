from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Construction.Chamfers.ChmfPlan import ChmfPlan
from convert.adapters.solidworks.Archive.Construction.Part.Equations.SizedPlan import (
    SizedPlan,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.BlindPlan import (
    BlindPlan,
)
from convert.adapters.solidworks.Archive.Construction.Shells.OpenShellPlan import (
    OpenShellPlan,
)
from convert.adapters.solidworks.Container.Container import (
    SldprtArchive,
    SldprtFormatError,
)
from convert.adapters.solidworks.Core.Preparation.StockCut.TwoStockPlan import (
    TwoStockPlan,
)
from convert.adapters.solidworks.Core.Preparation.Sweeps.SweepIntent import SweepIntent
from convert.adapters.solidworks.Core.TypedResolved.Geometry.BuildBlock import (
    BuildBlock,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Conics.BuildConic import (
    BuildConic,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ProveBoss import (
    KBossPlan,
    ProveBoss,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.ShellSolid import (
    ShellSolid,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.Stocks.StockSolids import (
    StockSolids,
)
from convert.adapters.solidworks.Core.TypedResolved.Geometry.SweepSolid import (
    SweepSolid,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import FeatureKind


# failed regeneration must preserve the missing payload refusal on strict reads and omit speculative geometry on partial reads
def BossSolid(
    Document: CadDocument, Archive: SldprtArchive, Strict: bool
) -> CadDocument:
    try:
        Design, PlanValue = ProveBoss(Document, Archive)
        return PlanSolid(Document, Design, PlanValue)
    except (IndexError, KeyError, ArithmeticError, TypeError, ValueError) as ErrorInfo:
        if Strict:
            if any(
                Feature.kind == FeatureKind.KSweep
                for Feature in Document.feature_timeline
            ):
                raise SldprtFormatError(
                    "Generated sweep has no proven solid"
                ) from ErrorInfo
            raise SldprtFormatError(
                "SLDPRT contains no readable Parasolid payload"
            ) from ErrorInfo
        return Document


# only a validated plan can supply geometry for a generated source or an isolated design preview
def PlanSolid(
    Document: CadDocument, Design: CadDocument, PlanValue: KBossPlan | BlindPlan
) -> CadDocument:
    if isinstance(PlanValue, TwoStockPlan):
        return StockSolids(Document, PlanValue)
    (BodyValue,) = Document.bodies
    MassValue = None
    if isinstance(PlanValue, SweepIntent):
        Model, Summary, Centre, MassValue = SweepSolid(PlanValue, BodyValue.id)
    elif isinstance(PlanValue, (BlindPlan, SizedPlan, ChmfPlan)):
        Model, Summary, Centre = BuildBlock(PlanValue, BodyValue.id)
    elif isinstance(PlanValue, OpenShellPlan):
        Model, Summary, Centre = ShellSolid(PlanValue, BodyValue.id)
    else:
        Model, Summary, Centre = BuildConic(Design)
    if Model.validate(frozenset((BodyValue.id,))):
        raise ValueError("Invalid generated boss body")
    Attributes = FreezeMapping(
        {
            **BodyValue.attributes,
            "solidworks.body_centroid_mm": (Centre.x, Centre.y, Centre.z),
            **({"solidworks.body_mass_kg": MassValue} if MassValue is not None else {}),
        }
    )
    Bound = ReplaceValue(BodyValue, topology=Summary, attributes=Attributes)
    return ReplaceValue(Document, bodies=(Bound,), brep=Model)
