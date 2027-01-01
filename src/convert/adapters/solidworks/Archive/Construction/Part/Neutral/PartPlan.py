from typing import TypeAlias

from convert.adapters.solidworks.Archive.Construction.Capsules.Neutral.CapsulePlan import (
    CapsulePlan,
)
from convert.adapters.solidworks.Archive.Construction.Ellipse.EllipsePlan import (
    EllipsePlan,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.BlindPlan import (
    BlindPlan,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.CirclePlan import (
    CirclePlan,
)

# archive writers need a shared public type for every supported contour
__all__ = ["KPartPlan", "KBuildPlan"]

# proved contours use the same part model and archive streams
KPartPlan: TypeAlias = BlindPlan | CirclePlan | EllipsePlan

# internal capsule preparation shares the stream emitters while publication keeps its narrower plan set
KBuildPlan: TypeAlias = KPartPlan | CapsulePlan
