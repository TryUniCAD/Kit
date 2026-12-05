from interchange.brep.Topology.BrepModel import BrepModel


# exact table inventories prevent a mirror body from borrowing or hiding otherwise valid unrelated topology records
def ReadMirrIds(Model: BrepModel) -> dict[str, frozenset[str]]:
    return {
        "bodies": frozenset(Value.id for Value in Model.bodies),
        "regions": frozenset(Value.id for Value in Model.regions),
        "shell_uses": frozenset(Value.id for Value in Model.shell_uses),
        "shells": frozenset(Value.id for Value in Model.shells),
        "face_uses": frozenset(Value.id for Value in Model.face_uses),
        "faces": frozenset(Value.id for Value in Model.faces),
        "loops": frozenset(Value.id for Value in Model.loops),
        "coedges": frozenset(Value.id for Value in Model.coedges),
        "edges": frozenset(Value.id for Value in Model.edges),
        "vertices": frozenset(Value.id for Value in Model.vertices),
        "curves": frozenset(Value.id for Value in Model.curves),
        "surfaces": frozenset(Value.id for Value in Model.surfaces),
    }
