from dataclasses import dataclass as DataClass

from convert.adapters.solidworks.Archive.Construction.Part.Neutral.BlindPlan import (
    BlindPlan,
)


# an anchored rectangle owns two sketch sizes and may derive its depth from the width
@DataClass(frozen=True, slots=True)
class SizedPlan(BlindPlan):
    HasEquation: bool = False
