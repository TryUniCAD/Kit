from collections.abc import Iterator

from convert.adapters.solidworks.Assembly.Placement.ComposeRigid import ComposeRigid
from convert.adapters.solidworks.Assembly.Placement.WorldPlacement import WorldPlacement
from interchange.assembly.AssemblyEnums import ComponentKind
from interchange.assembly.ComponentInstance import ComponentInst
from interchange.assembly.TransformMatrix import KIdentityMatrix
from interchange.document.Models.DocumentModel import AssemblyData


# model references can point at a shared assembly but every edge must belong to exactly one assembly definition
def OwnerIndex(Assembly: AssemblyData) -> dict[str, list[ComponentInst]]:
    Kinds = {Entry.id: Entry.kind for Entry in Assembly.definitions}
    if len(Kinds) != len(Assembly.definitions) or not all(Kinds):
        raise ValueError("assembly placement requires unique definition ids")
    if Kinds.get(Assembly.root_definition_id) != ComponentKind.KAssembly:
        raise ValueError("assembly placement requires an assembly root")
    Children: dict[str, list[ComponentInst]] = {}
    Known: set[str] = set()
    for Child in Assembly.instances:
        Owner = Child.owner_definition_id
        if not Child.id or Child.id in Known:
            raise ValueError("assembly placement requires unique instance ids")
        if (
            Kinds.get(Owner) != ComponentKind.KAssembly
            or Child.definition_id not in Kinds
        ):
            raise ValueError("assembly placement has an unknown owner or target")
        Siblings = Children.setdefault(Owner, [])
        if Siblings and Siblings[-1].order >= Child.order:
            raise ValueError("assembly placement requires native sibling order")
        Siblings.append(Child)
        Known.add(Child.id)
    return Children


# flexible subassemblies need per occurrence solutions which a single shared child transform cannot supply
def PlaceChild(Parent: WorldPlacement | None, Child: ComponentInst) -> WorldPlacement:
    if Child.flexible:
        raise ValueError("assembly placement requires rigid components")
    Prefix = Parent.InstancePath if Parent else ()
    Outer = Parent.WorldValue if Parent else KIdentityMatrix
    return WorldPlacement(
        InstancePath=(*Prefix, Child.id),
        OwnerDefinitionId=Child.owner_definition_id,
        DefinitionId=Child.definition_id,
        ConfigurationName=Child.configuration_name,
        ConfigurationId=Child.configuration_id,
        LocalValue=Child.transform,
        WorldValue=ComposeRigid(Outer, Child.transform),
        LocalSuppressed=Child.suppressed,
        PathSuppressed=Child.suppressed or bool(Parent and Parent.PathSuppressed),
        LocalHidden=Child.hidden,
        PathHidden=Child.hidden or bool(Parent and Parent.PathHidden),
    )


# a lazy walk bounds expansion by the supplied path records and permits repeated definitions on separate branches
def PlacementWalk(Assembly: AssemblyData) -> Iterator[WorldPlacement]:
    Children = OwnerIndex(Assembly)
    RootId = Assembly.root_definition_id
    Active = {RootId}
    Stack: list[tuple[WorldPlacement | None, Iterator[ComponentInst]]] = [
        (None, iter(Children.get(RootId, [])))
    ]
    while Stack:
        Parent, Entries = Stack[-1]
        Child = next(Entries, None)
        if Child is None:
            _ = Stack.pop()
            Active.remove(Parent.DefinitionId if Parent else RootId)
            continue
        Target = Child.definition_id
        if Target in Active:
            raise ValueError("assembly placement encountered a definition cycle")
        Position = PlaceChild(Parent, Child)
        yield Position
        if Target in Children:
            Active.add(Target)
            Stack.append((Position, iter(Children[Target])))
