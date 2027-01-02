from pathlib import Path as FilePath
from typing import cast as CastValue

from pytest import approx as NearValue

from convert.adapters.solidworks.Assembly.Placement.WorldPlacements import (
    WorldPlacements,
)
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.Assembly.Placement.MakeWorldDoc import MakeWorldDoc

# signed axis permutations give the six expected poses independently of matrix multiplication and native storage order
KWorldRows = (
    (0, 0, -1, 100, 0, 1, 0, 200, 1, 0, 0, 300),
    (0, -1, 0, 70, 0, 0, -1, 220, 1, 0, 0, 310),
    (0, 0, -1, 91, -1, 0, 0, 207, 0, 1, 0, 296),
    (0, -1, 0, -50, 1, 0, 0, 25, 0, 0, 1, 60),
    (0, 0, 1, -70, 1, 0, 0, 35, 0, 1, 0, 90),
    (1, 0, 0, -57, 0, 1, 0, 21, 0, 0, 1, 69),
)


# shared local edges of the occurrence tree require distinct root poses under the two rotated parents
def TestWorldRead(TmpPath: FilePath) -> None:
    Source = MakeWorldDoc(TmpPath)
    Exported = Source.to_json()
    Baseline = WorldPlacements(Source)
    assert Source.to_json() == Exported
    for Document in (Source, CadDocument.from_json(Exported)):
        Assembly = Document.assembly
        assert Assembly is not None and Document.validate() == ()
        Positions = WorldPlacements(Document)
        assert Positions == Baseline
        Instances = {Entry.id: Entry for Entry in Assembly.instances}
        Paths = CastValue(
            tuple[dict[str, object], ...], Assembly.attributes["flattened_occurrences"]
        )
        for Position, Entry in zip(Positions, Paths, strict=True):
            assert Position.InstancePath == Entry["instance_path"]
            Target = Instances[Position.InstancePath[-1]]
            assert (
                Position.DefinitionId == Target.definition_id == Entry["definition_id"]
            )
            assert Position.OwnerDefinitionId == Target.owner_definition_id
            assert Position.ConfigurationName == Target.configuration_name
            assert Position.LocalValue == Target.transform
            if len(Position.InstancePath) == 1:
                assert Position.WorldValue == Position.LocalValue
        Parents = Assembly.children(Assembly.root_definition_id)[-2:]
        Children = Assembly.children(Parents[0].definition_id)
        assert (
            Parents[0].id != Parents[1].id
            and Parents[0].definition_id == Parents[1].definition_id
        )
        Expected = tuple(
            (Parent.id, *Suffix)
            for Parent in Parents
            for Suffix in ((), (Children[0].id,), (Children[1].id,))
        )
        assert tuple(Position.InstancePath for Position in Positions[-6:]) == Expected
        for Position, Matrix in zip(Positions[-6:], KWorldRows, strict=True):
            assert Position.WorldValue.values == NearValue(
                (*Matrix, 0, 0, 0, 1), abs=1e-12, rel=0
            )
