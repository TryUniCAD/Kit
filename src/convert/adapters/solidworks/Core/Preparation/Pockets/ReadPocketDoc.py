from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Construction.Pockets.Neutral.ProjectPocket import (
    ProjectPocket,
)
from convert.adapters.solidworks.Core.Preparation.Pockets.ReadPocketSteps import (
    ReadPocketSteps,
)
from convert.adapters.solidworks.Core.Preparation.Readback.ColdPartDoc import (
    ColdPartDoc,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument


# an editable pocket needs the displayed millimetres and original identities without cached geometry or archive provenance
def ReadPocketDoc(Document: CadDocument, NameValue: str) -> CadDocument:
    Document.assert_valid()
    Outline, Profile = Document.sketches
    if (
        len(Document.configurations) != 1
        or Outline.attributes.get("typed_line_loop") is not True
        or Profile.attributes.get("typed_curve") != "circle"
    ):
        raise ValueError("SOLIDWORKS pocket edits require one resolved stock and tool")
    Stock, Cutter, Drivers = ReadPocketSteps(Document)
    Sketches = tuple(
        ReplaceValue(
            Sketch,
            entities=tuple(
                ReplaceValue(Entity, attributes=FreezeMapping(), provenance=None)
                for Entity in Sketch.entities
            ),
            constraints=tuple(
                ReplaceValue(Relation, attributes=FreezeMapping(), provenance=None)
                for Relation in Sketch.constraints
            ),
            attributes=FreezeMapping(),
            provenance=None,
        )
        for Sketch in Document.sketches
    )
    Steps = (
        ReplaceValue(
            Stock,
            order=0,
            input_feature_ids=(),
            attributes=FreezeMapping(),
            provenance=None,
        ),
        ReplaceValue(
            Cutter,
            order=1,
            input_feature_ids=(Stock.id,),
            attributes=FreezeMapping(),
            provenance=None,
        ),
    )
    Design = ColdPartDoc(Document, NameValue, Drivers, Sketches, Steps, Document.bodies)
    _ = ProjectPocket(Design)
    return Design
