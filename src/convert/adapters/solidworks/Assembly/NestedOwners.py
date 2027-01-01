from collections import defaultdict, deque

from convert.adapters.solidworks.Assembly.Assembly import NativeAsm, NativeAsmItem
from convert.adapters.solidworks.Container.Container import SldprtFormatError


# the same occurrence fields must constrain both the referenced definition and its eventual mate path
def OwnerKey(Owner: int, Child: NativeAsmItem) -> tuple[int, str, int, int]:
    return Owner, Child.name.casefold(), Child.reference_number, Child.feature_id


# distinct physical definitions cannot be represented by one dictionary entry with a shared native id
def CheckOwners(Assembly: NativeAsm) -> None:
    Owners = {Entry.object_id for Entry in Assembly.definitions}
    Children = {Entry.object_id for Entry in Assembly.occurrences}
    if len(Owners) != len(Assembly.definitions) or len(Children) != len(
        Assembly.occurrences
    ):
        raise SldprtFormatError("nested mate mapping requires unique native ids")


# a sibling file with a different configuration cannot supply ownership evidence for ambiguous components
def CheckSelection(
    Parent: NativeAsm, Nested: NativeAsm, Choices: dict[int, frozenset[int]]
) -> None:
    if not any(len(Values) > 1 for Values in Choices.values()):
        return
    (Target,) = Choices[Nested.root_definition_id]
    Expected = next(Entry for Entry in Parent.definitions if Entry.object_id == Target)
    Actual = next(
        Entry
        for Entry in Nested.definitions
        if Entry.object_id == Nested.root_definition_id
    )
    if (
        Actual.document_type != "ASSEMBLY"
        or Expected.configuration_name
        and Actual.configuration_name
        and Expected.configuration_name.casefold()
        != Actual.configuration_name.casefold()
    ):
        raise SldprtFormatError(
            "nested mate mapping has conflicting assembly configurations"
        )


# only a resolved owner can narrow a repeated filename to the child selected by its occurrences
def NarrowOwners(
    Parent: NativeAsm, Nested: NativeAsm, Choices: dict[int, frozenset[int]]
) -> dict[int, int]:
    CheckOwners(Parent)
    CheckOwners(Nested)
    CheckSelection(Parent, Nested, Choices)
    Targets: defaultdict[tuple[int, str, int, int], set[int]] = defaultdict(set)
    for Target in Parent.occurrences:
        Targets[OwnerKey(Target.owner_definition_id, Target)].add(Target.definition_id)
    Children: defaultdict[int, list[NativeAsmItem]] = defaultdict(list)
    for Child in Nested.occurrences:
        Children[Child.owner_definition_id].append(Child)
    Remaining = Choices.copy()
    Pending = deque(Owner for Owner, Values in Remaining.items() if len(Values) == 1)
    Result: dict[int, int] = {}
    while Pending:
        Owner = Pending.popleft()
        (Resolved,) = Remaining[Owner]
        Result[Owner] = Resolved
        for Child in Children[Owner]:
            ChildId = Child.definition_id
            Before = Remaining[ChildId]
            if len(Choices[ChildId]) > 1 and (
                not Child.name.strip()
                or Child.feature_id < 1
                or Child.reference_number < 1
            ):
                raise SldprtFormatError(
                    "nested mate mapping lacks an occurrence identity"
                )
            Matches = Before.intersection(Targets[OwnerKey(Resolved, Child)])
            if not Matches:
                raise SldprtFormatError(
                    f"nested occurrence {Child.name!r} has no consistent root mapping"
                )
            Remaining[ChildId] = Matches
            if len(Before) > 1 and len(Matches) == 1:
                Pending.append(ChildId)
    if len(Result) != len(Choices) or len(set(Result.values())) != len(Result):
        raise SldprtFormatError("nested definitions require unique root mappings")
    return Result
