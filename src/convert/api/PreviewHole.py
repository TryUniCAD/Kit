from convert.Commands.Qualified.Holes.PreviewHole import (
    MakeHoleView,
    SimpleHoleSpec as SimpleHoleSpec,
)
from interchange.document.Models.DocumentModel import CadDocument


# both preview modes must return valid documents built from an explicit hole specification
def PreviewHole(Sizes: SimpleHoleSpec, *, IncludeBrep: bool = True) -> CadDocument:
    if type(Sizes) is not SimpleHoleSpec or type(IncludeBrep) is not bool:
        raise ValueError(
            "a simple hole specification and an explicit boolean are required"
        )
    Projected = MakeHoleView(Sizes, IncludeBrep)
    Projected.assert_valid()
    return Projected
