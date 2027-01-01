from typing import TypeAlias

from convert.adapters.solidworks.Archive.Construction.Part.Neutral.BlindPlan import (
    BlindPlan,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.CirclePlan import (
    CirclePlan,
)

# archive writers need a shared public type for both supported contours
__all__ = ["KPartPlan"]

# both proved contours use the same part model and archive streams
KPartPlan: TypeAlias = BlindPlan | CirclePlan
