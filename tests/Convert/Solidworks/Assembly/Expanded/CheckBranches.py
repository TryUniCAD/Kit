from typing import cast as CastValue

from interchange.document.Models.DocumentModel import AssemblyData


# each placement owns two repeated descendants whose local ids stay fixed while their parent ids change
def CheckBranches(
    Baseline: AssemblyData, Assembly: AssemblyData, Labels: tuple[str, str]
) -> None:
    RootId = Assembly.root_definition_id
    RootName = Assembly.definition(RootId).name
    Parents = Assembly.children(RootId)[-2:]
    assert tuple(Parent.name for Parent in Parents) == tuple(
        f"{Label}-1" for Label in Labels
    )
    assert Parents[0].id != Parents[1].id
    assert Parents[0].definition_id == Parents[1].definition_id
    Shared = Assembly.definition(Parents[0].definition_id)
    Children = Baseline.children(Shared.id)
    assert len(Children) == 2
    Before = CastValue(
        tuple[dict[str, object], ...], Baseline.attributes["flattened_occurrences"]
    )
    After = CastValue(
        tuple[dict[str, object], ...], Assembly.attributes["flattened_occurrences"]
    )
    assert (
        Assembly.attributes["flattened_occurrence_count"]
        == len(After)
        == len(Before) + 6
    )
    assert After[:-6] == Before
    for Index, Parent in enumerate(Parents):
        Prefix = f"{Parent.name}@{RootName}"
        Branch = After[len(Before) + 3 * Index : len(Before) + 3 * Index + 3]
        for Entry, Target in zip(Branch, (Parent, *Children), strict=True):
            Direct = Target is Parent
            assert Entry["occurrence_id"] == Target.id
            assert Entry["definition_id"] == Target.definition_id
            assert Entry["depth"] == (0 if Direct else 1)
            assert Entry["instance_path"] == (
                (Parent.id,) if Direct else (Parent.id, Target.id)
            )
            assert Entry["path"] == (
                Prefix if Direct else f"{Prefix}/{Target.name}@{Shared.name}"
            )
