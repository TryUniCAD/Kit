# only the sweep constructor supplies both linked identities for a populated ghost manager
class SweepGhostRows(dict[str, object]):

    # the path and section share one sweep owner and are emitted in reverse allocation order
    def __init__(self, SectionId: int, PathId: int, Identifier: int) -> None:
        GhostRows = tuple(
            {
                "o": {
                    "f08": NodeId,
                    "f0c": 8,
                    "f10": 0,
                    "fc0": -1,
                    "fa0": ({"v": Identifier},),
                    "has_f50": 0,
                    "ff0": (),
                }
            }
            for NodeId in (PathId, SectionId)
        )
        super().__init__(f80=PathId, fe0=len(GhostRows), objects=GhostRows)
