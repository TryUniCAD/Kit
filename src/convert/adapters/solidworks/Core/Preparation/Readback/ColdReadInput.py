from convert.adapters.solidworks.Core.Preparation.Readback.ReadColdChmf import (
    ReadColdChmf,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ReadColdCut import (
    ReadColdCut,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ReadColdPlain import (
    ReadColdPlain,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ReadColdShell import (
    ReadColdShell,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ReadColdSweep import (
    ReadColdSweep,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumFeatures import BooleanOp, FeatureKind


# only the shared plain inputs reach construction while the enclosing writer verifies all readback state
def ColdReadInput(Document: CadDocument, NameValue: str) -> CadDocument:
    if (
        Document.assembly is not None
        or Document.brep_payloads
        or Document.meshes
        or Document.materials
        or len(Document.configurations) != 1
    ):
        raise ValueError(
            "SOLIDWORKS cold readback requires one ordinary body and profile"
        )
    Kinds = {Feature.kind for Feature in Document.feature_timeline}
    if FeatureKind.KSweep in Kinds:
        return ReadColdSweep(Document, NameValue)
    if FeatureKind.KChamfer in Kinds:
        return ReadColdChmf(Document, NameValue)
    if FeatureKind.KShell in Kinds:
        return ReadColdShell(Document, NameValue)
    if any(
        Feature.operation == BooleanOp.KCutOperation
        for Feature in Document.feature_timeline
    ):
        return ReadColdCut(Document, NameValue)
    return ReadColdPlain(Document, NameValue)
