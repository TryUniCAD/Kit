from convert.adapters.solidworks.Assembly.Assembly import NativeAsm, NativeAsmItem
from convert.adapters.solidworks.Container.Container import SldprtFormatError

# local names can recur under unrelated owners and collide with numbered aliases
KChildIndex = dict[tuple[int, str], list[NativeAsmItem]]


# both native spellings must identify the same occurrence without counting one item twice
def IndexMateNames(Source: NativeAsm) -> KChildIndex:
    Children: KChildIndex = {}
    for Entry in Source.occurrences:
        for Label in {
            Entry.name.strip().casefold(),
            f"{Entry.name}-{Entry.reference_number}".strip().casefold(),
        }:
            Children.setdefault((Entry.owner_definition_id, Label), []).append(Entry)
    return Children


# an unresolved label retains the existing empty path but a collision cannot select an owner
def ResolveMate(
    OwnerId: int, Children: KChildIndex, ItemMap: dict[int, int], ComponentPath: str
) -> tuple[int, ...]:
    if not ComponentPath:
        return ()
    Result: list[int] = []
    for RawSegment in ComponentPath.split("/"):
        Segment = RawSegment.split("@", 1)[0].strip().casefold()
        Candidates = Children.get((OwnerId, Segment))
        if not Candidates:
            return ()
        if len(Candidates) != 1:
            raise SldprtFormatError(
                f"mate component path segment {RawSegment!r} has {len(Candidates)} hierarchy mappings"
            )
        Child = Candidates[0]
        Mapped = ItemMap.get(Child.object_id)
        if Mapped is None:
            raise SldprtFormatError(
                f"mate component path references unmapped occurrence {Child.object_id}"
            )
        Result.append(Mapped)
        OwnerId = Child.definition_id
    return tuple(Result)


# every path must resolve under the source error boundary before any payload or rule is published
def MapMatePaths(
    Source: NativeAsm, ItemMap: dict[int, int]
) -> dict[str, tuple[int, ...]]:
    Children = IndexMateNames(Source)
    Paths: dict[str, tuple[int, ...]] = {}
    for Entries in Source.mate_lists:
        for Record in Entries.mates:
            if Record.kind == "group":
                continue
            for Entity in Record.entities:
                Label = Entity.component_path
                if Label not in Paths:
                    Paths[Label] = ResolveMate(
                        Source.root_definition_id, Children, ItemMap, Label
                    )
    return Paths
