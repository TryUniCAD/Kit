from typing import cast as CastValue

from interchange.document.Models.DocumentModel import AssemblyData


# each new owner repeats all three child mates while every existing mate occurrence retains its identity
def CheckMatePaths(Baseline: AssemblyData, Assembly: AssemblyData) -> None:
    Before = CastValue(
        tuple[dict[str, object], ...], Baseline.attributes["flattened_mate_occurrences"]
    )
    After = CastValue(
        tuple[dict[str, object], ...], Assembly.attributes["flattened_mate_occurrences"]
    )
    assert (
        Assembly.attributes["flattened_mate_occurrence_count"]
        == len(After)
        == len(Before) + 6
    )
    assert len({Entry["id"] for Entry in After}) == len(After)
    Previous = {Entry["id"] for Entry in Before}
    assert tuple(Entry for Entry in After if Entry["id"] in Previous) == Before
    RootId = Assembly.root_definition_id
    RootName = Assembly.definition(RootId).name
    for Parent in Assembly.children(RootId)[-2:]:
        Owned = {
            Entry.id
            for Entry in Baseline.mates
            if Entry.owner_definition_id == Parent.definition_id
        }
        assert len(Owned) == 3
        Matches = tuple(
            Entry for Entry in After if Entry["owner_instance_path"] == (Parent.id,)
        )
        assert len(Matches) == 3 and {Entry["mate_id"] for Entry in Matches} == Owned
        for Entry in Matches:
            assert Entry["owner_definition_id"] == Parent.definition_id
            assert Entry["owner_occurrence_path"] == f"{Parent.name}@{RootName}"
