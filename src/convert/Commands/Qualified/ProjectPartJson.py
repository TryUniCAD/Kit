from dataclasses import replace as ReplaceValue
from pathlib import PureWindowsPath

from convert.adapters.solidworks.Core.Native import KRefSupportSource
from convert.adapters.solidworks.Core.Preparation.PartCaps import KPartWriteCaps
from convert.adapters.solidworks.Core.Preparation.Readback.ColdReadInput import (
    ColdReadInput,
)
from convert.Commands.Qualified.ReadModelFields import KLocatorField
from convert.Commands.Qualified.ReadPartSizes import ReadPartSizes
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Enums.EnumDocument import Capability

# measured projections and edits must share the locator key used by the independent json reader
KPartLocator = KLocatorField

# a different save event would invalidate the source digest even with identical geometry
KPartEpoch = "solidworks.part_epoch"

# the original driving values let an edited model reconstruct its exact baseline independently
KPartSizes = "solidworks.original_sizes"


# exact regeneration proves each support plane so a guessed reader source becomes explicit here
def ProjectPartJson(Document: CadDocument, Locator: str, Epoch: int) -> CadDocument:
    Plain = ColdReadInput(Document, PureWindowsPath(Locator).stem)
    return PartProjection(Document, Plain, Locator, Epoch)


# generated profiles share a verified support marker and the original driver values across edit families
def PartProjection(
    Document: CadDocument, Plain: CadDocument, Locator: str, Epoch: int
) -> CadDocument:
    if any(
        Profile.attributes.get("support_plane_source") is None
        or Profile.attributes.get("unframed_support_plane_native_id") is not None
        for Profile in Document.sketches
    ):
        raise ValueError("Measured part JSON requires an explicit plane reference")
    Extras = {
        Capability.KSelections: bool(Plain.selections),
        Capability.KExpressions: any(
            Parameter.expression is not None for Parameter in Plain.parameters
        ),
    }
    return ReplaceValue(
        Plain,
        sketches=tuple(
            ReplaceValue(
                Profile,
                attributes=FreezeMapping({"support_plane_source": KRefSupportSource}),
            )
            for Profile in Plain.sketches
        ),
        capabilities=KPartWriteCaps
        | {Feature for Feature, IsPresent in Extras.items() if IsPresent},
        metadata=FreezeMapping(
            {
                **Plain.metadata,
                KPartLocator: Locator,
                KPartEpoch: Epoch,
                KPartSizes: ReadPartSizes(Plain),
            }
        ),
    )
