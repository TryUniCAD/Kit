from collections.abc import Mapping
from typing import cast as CastValue

from convert.adapters.solidworks.Core.Native import KRefSupportSource
from convert.adapters.solidworks.Core.Preparation.Equations.PlanSizedPart import (
    PlanSizedPart,
)
from convert.adapters.solidworks.Core.Preparation.PartCaps import KPartWriteCaps
from convert.Commands.Qualified.PartDesign import PartDesign
from convert.Commands.Qualified.ProjectPartJson import (
    KPartEpoch,
    KPartLocator,
    KPartSizes,
)
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumDocument import Capability


# the same dimension name identifies both sketch width and boss depth so only validated owners can select a link
def IsDepthLinked(Document: CadDocument) -> bool:
    Document.assert_valid()
    Locator = Document.metadata.get(KPartLocator)
    Recorded = Document.metadata.get(KPartSizes)
    if (
        type(Locator) is not str
        or type(Document.metadata.get(KPartEpoch)) is not int
        or not isinstance(Recorded, Mapping)
        or set(Document.metadata) != {"name", KPartLocator, KPartEpoch, KPartSizes}
        or len(Document.sketches) != 1
        or Document.sketches[0].attributes
        != {"support_plane_source": KRefSupportSource}
    ):
        raise ValueError("A depth link requires a generated rectangle projection")
    Intent = PlanSizedPart(PartDesign(Document, Locator))
    Required = KPartWriteCaps
    if Intent.HasEquation:
        Required = Required | {Capability.KExpressions}
    Owners = set(Document.sketches[0].parameter_ids)
    if (
        Intent.NameValue != Document.metadata["name"]
        or Document.capabilities != Required
        or set(CastValue(Mapping[str, object], Recorded))
        not in (Owners, Owners | {Intent.ParameterId})
    ):
        raise ValueError("Depth link disagrees with the original rectangle owners")
    return Intent.HasEquation
