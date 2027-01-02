from convert.adapters.solidworks.Assembly.Assembly import NativeAsm
from convert.adapters.solidworks.Assembly.MatePaths import IndexMateNames
from convert.adapters.solidworks.Container.Format import IsComponentPath


# local names can contain separators so exact paths must check aliases against their original tree edges
def ExactTargets(
    Native: NativeAsm, Aliases: dict[tuple[int, str], set[int]]
) -> dict[str, int | None]:
    Children = {Entry.object_id: Entry for Entry in Native.occurrences}
    Branch = [True]
    Expanded: dict[str, int | None] = {}
    for Entry in Native.occurrence_paths:
        Child = Children[Entry.occurrence_id]
        Numbered = f"{Child.name}-{Child.reference_number}".strip().casefold()
        Owners = Aliases.get((Child.owner_definition_id, Numbered))
        Valid = Branch[Entry.depth] and Owners == {Entry.definition_id}
        Branch[Entry.depth + 1 :] = [Valid]
        Label = Entry.path.casefold()
        if (
            not Valid
            or Expanded.setdefault(Label, Entry.definition_id) != Entry.definition_id
        ):
            Expanded[Label] = None
    return Expanded


# display records can preserve an older assembly caption while the local instance names remain current
def DisplayTarget(
    RootId: int,
    Aliases: dict[tuple[int, str], set[int]],
    Expanded: dict[str, int | None],
    Label: str,
) -> int | None:
    KeyValue = Label.casefold()
    if not IsComponentPath(Label):
        return Expanded.get(KeyValue)
    Owner = RootId
    for Segment in Label.split("/"):
        Instance = Segment.partition("@")[0]
        Matches = Aliases.get((Owner, Instance.strip().casefold()))
        if not Matches:
            return Expanded.get(KeyValue)
        if len(Matches) != 1:
            return None
        (Owner,) = Matches
    return Owner if Expanded.get(KeyValue, Owner) == Owner else None


# a definition can share its tessellation across instances but ambiguous cache labels cannot prove source coverage
def MeshOwners(Native: NativeAsm) -> dict[str, int]:
    if not Native.display_components:
        return {}
    Parents = {
        Model.object_id
        for Model in Native.definitions
        if Model.document_type == "ASSEMBLY"
    }
    Aliases = {
        Label: {Entry.definition_id for Entry in Candidates}
        for Label, Candidates in IndexMateNames(Native).items()
        if Label[0] in Parents
    }
    Expanded = ExactTargets(Native, Aliases)
    Result: dict[str, int] = {}
    for Component in Native.display_components:
        Label = Component.occurrence_path
        Target = DisplayTarget(Native.root_definition_id, Aliases, Expanded, Label)
        if Target is None:
            continue
        Result[Label] = Target
    return Result
