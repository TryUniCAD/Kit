from convert.adapters.solidworks.Assembly.Assembly import NativeAsm
from convert.adapters.solidworks.Assembly.MatePaths import IndexMateNames


# display records can preserve an older assembly caption while the local instance names remain current
def DisplayTarget(
    RootId: int, Aliases: dict[tuple[int, str], set[int]], Label: str
) -> int | None:
    Owner = RootId
    for Segment in Label.split("/"):
        Instance, Separator, Caption = Segment.partition("@")
        if (
            not Separator
            or not Caption.strip()
            or "@" in Caption
            or not Instance.strip()
        ):
            return None
        Matches = Aliases.get((Owner, Instance.strip().casefold()))
        if not Matches or len(Matches) != 1:
            return None
        (Owner,) = Matches
    return Owner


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
    Expanded: dict[str, set[int]] = {}
    for Entry in Native.occurrence_paths:
        Expanded.setdefault(Entry.path.casefold(), set()).add(Entry.definition_id)
    Result: dict[str, int] = {}
    for Component in Native.display_components:
        Label = Component.occurrence_path
        Target = DisplayTarget(Native.root_definition_id, Aliases, Label)
        if Target is None:
            continue
        Direct = Expanded.get(Label.casefold())
        if Direct is not None and Direct != {Target}:
            continue
        Result[Label] = Target
    return Result
