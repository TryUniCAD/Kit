from collections.abc import Callable

from convert.adapters.solidworks.Assembly.Assembly import NativeAsm
from convert.adapters.solidworks.Container.Container import SldprtFormatError


# the component tree emits each parent before its descendants so depth selects the exact preceding branch
def InstanceChains(
    Native: NativeAsm, InstanceId: Callable[[int], str]
) -> tuple[tuple[str, ...], ...]:
    Children = {Entry.object_id: Entry for Entry in Native.occurrences}
    if len(Children) != len(Native.occurrences):
        raise SldprtFormatError("assembly paths require unique occurrence ids")
    Branch: list[str] = []
    Owners = [Native.root_definition_id]
    Result: list[tuple[str, ...]] = []
    for Entry in Native.occurrence_paths:
        Depth = Entry.depth
        Child = Children.get(Entry.occurrence_id)
        if (
            not 0 <= Depth < len(Owners)
            or Child is None
            or Child.owner_definition_id != Owners[Depth]
            or Child.definition_id != Entry.definition_id
        ):
            raise SldprtFormatError("assembly path disagrees with its component owner")
        Branch[Depth:] = [InstanceId(Child.object_id)]
        Owners[Depth + 1 :] = [Child.definition_id]
        Result.append(tuple(Branch))
    return tuple(Result)
