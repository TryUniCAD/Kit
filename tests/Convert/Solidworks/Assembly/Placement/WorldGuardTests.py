from dataclasses import replace as ReplaceValue
from pathlib import Path as FilePath
from typing import cast as CastValue

from pytest import raises as RaisesError

from convert.adapters.solidworks.Assembly.Placement.WorldPlacements import (
    WorldPlacements,
)
from interchange.assembly.TransformMatrix import KIdentityValues, TransformMatrix
from interchange.document.Models.DocumentModel import CadDocument
from tests.Convert.Solidworks.Assembly.Placement.MakeWorldDoc import MakeWorldDoc


# a reflected or sheared ancestor makes every descendant placement unreliable even when its local matrix is rigid
def RefuseFrames(Document: CadDocument) -> None:
    Assembly = Document.assembly
    assert Assembly is not None
    First, Second = Assembly.children(Assembly.root_definition_id)[-2:]
    Matrices = (
        (2.0, *KIdentityValues[1:]),
        (-1.0, *KIdentityValues[1:]),
        (1.0, 0.25, *KIdentityValues[2:]),
        (*KIdentityValues[:3], float("inf"), *KIdentityValues[4:]),
        (*KIdentityValues[:3], True, *KIdentityValues[4:]),
        (*KIdentityValues[:12], 0.5, 0.0, 0.0, 1.0),
        KIdentityValues[:-1],
    )
    for Invalid in (
        ReplaceValue(Second, flexible=True),
        ReplaceValue(Second, order=First.order),
        ReplaceValue(Second, owner_definition_id=Second.definition_id),
        ReplaceValue(Second, definition_id=Assembly.root_definition_id),
        ReplaceValue(Second, hidden=CastValue(bool, "false")),
        ReplaceValue(Second, suppressed=CastValue(bool, 0)),
        ReplaceValue(Second, configuration_id=CastValue(str, 0)),
        ReplaceValue(Second, id=First.id),
        *(
            ReplaceValue(Second, transform=TransformMatrix(Values))
            for Values in Matrices
        ),
    ):
        Instances = tuple(
            Invalid if Entry.id == Second.id else Entry for Entry in Assembly.instances
        )
        Changed = ReplaceValue(Assembly, instances=Instances)
        with RaisesError(ValueError):
            _ = WorldPlacements(ReplaceValue(Document, assembly=Changed))


# both repeated children have valid local identities so a different parent can silently redirect a plausible placement
def TestWorldGuards(TmpPath: FilePath) -> None:
    Document = MakeWorldDoc(TmpPath)
    Assembly = Document.assembly
    assert Assembly is not None
    Paths = CastValue(
        tuple[dict[str, object], ...], Assembly.attributes["flattened_occurrences"]
    )
    assert len(WorldPlacements(Document)) == len(Paths)
    RefuseFrames(Document)
    Roots = Assembly.children(Assembly.root_definition_id)
    Parent = Roots[-1]
    Other = next(
        Entry for Entry in Roots if Entry.definition_id != Parent.definition_id
    )
    Final = Paths[-1]
    assert Final["occurrence_id"] == Paths[-4]["occurrence_id"]
    Missing = dict(Final)
    del Missing["instance_path"]
    for Ending in (
        (),
        (Missing,),
        ({**Final, "instance_path": (Other.id, Final["occurrence_id"])},),
        ({**Final, "instance_path": Paths[-4]["instance_path"]},),
        ({**Final, "definition_id": Parent.definition_id},),
        ({**Final, "occurrence_id": Parent.id},),
    ):
        Entries = Paths[:-1] + Ending
        Changed = ReplaceValue(
            Assembly,
            attributes={
                **Assembly.attributes,
                "flattened_occurrences": Entries,
                "flattened_occurrence_count": len(Entries),
            },
        )
        with RaisesError(ValueError):
            _ = WorldPlacements(ReplaceValue(Document, assembly=Changed))


# suppressing one placement of a shared module must not change its sibling or rewrite the cold local flags
def TestBranchFlags(TmpPath: FilePath) -> None:
    Document = MakeWorldDoc(TmpPath)
    Assembly = Document.assembly
    assert Assembly is not None
    First, Second = Assembly.children(Assembly.root_definition_id)[-2:]
    Instances = tuple(
        ReplaceValue(
            Entry, hidden=Entry.id == Second.id, suppressed=Entry.id == First.id
        )
        for Entry in Assembly.instances
    )
    Changed = ReplaceValue(
        Document, assembly=ReplaceValue(Assembly, instances=Instances)
    )
    Positions = WorldPlacements(CadDocument.from_json(Changed.to_json()))
    for Position in Positions[-6:]:
        RootId = Position.InstancePath[0]
        Direct = len(Position.InstancePath) == 1
        assert Position.PathSuppressed == (RootId == First.id)
        assert Position.PathHidden == (RootId == Second.id)
        assert Position.LocalSuppressed == (Direct and RootId == First.id)
        assert Position.LocalHidden == (Direct and RootId == Second.id)
        assert Position.ConfigurationId == next(
            Entry.configuration_id
            for Entry in Instances
            if Entry.id == Position.InstancePath[-1]
        )
