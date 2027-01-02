from dataclasses import replace as ReplaceValue
from pathlib import PureWindowsPath

from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument


# construction takes only the destination name while full regeneration separately validates projection metadata
def PartDesign(Document: CadDocument, Locator: str) -> CadDocument:
    return ReplaceValue(
        Document,
        sketches=tuple(
            ReplaceValue(Profile, attributes=FreezeMapping())
            for Profile in Document.sketches
        ),
        metadata=FreezeMapping({"name": PureWindowsPath(Locator).stem}),
    )
