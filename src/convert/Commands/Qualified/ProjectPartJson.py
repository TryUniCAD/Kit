from dataclasses import replace as ReplaceValue
from pathlib import PureWindowsPath

from convert.adapters.solidworks.Core.Native import KRefSupportSource
from convert.adapters.solidworks.Core.Preparation.PartCaps import KPartWriteCaps
from convert.adapters.solidworks.Core.Preparation.Readback.ColdReadInput import (
    ColdReadInput,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument

# the original self identity lets a moved document prove its source without opening that path
KPartLocator = "solidworks.part_locator"

# a different save event would invalidate the source digest even with identical geometry
KPartEpoch = "solidworks.part_epoch"

# the original driving length lets an edited model reconstruct its exact baseline independently
KPartDepth = "solidworks.original_depth_mm"


# the editable constructor needs explicit support evidence while the native scaffold remains independently reproducible
def ProjectPartJson(Document: CadDocument, Locator: str, Epoch: int) -> CadDocument:
    Plain = ColdReadInput(Document, PureWindowsPath(Locator).stem)
    Support = Document.sketches[0].attributes
    if (
        Support.get("support_plane_source") != KRefSupportSource
        or Support.get("unframed_support_plane_native_id") is not None
    ):
        raise ValueError("Measured part JSON requires an explicit plane reference")
    Sketch = ReplaceValue(
        Plain.sketches[0],
        attributes=FreezeMapping({"support_plane_source": KRefSupportSource}),
    )
    return ReplaceValue(
        Plain,
        sketches=(Sketch,),
        capabilities=KPartWriteCaps,
        metadata=FreezeMapping(
            {
                **Plain.metadata,
                KPartLocator: Locator,
                KPartEpoch: Epoch,
                KPartDepth: Plain.parameters[0].value.value,
            }
        ),
    )
