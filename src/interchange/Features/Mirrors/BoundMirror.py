from dataclasses import dataclass as MakeDataClass

from interchange.Features.FeatureContract import FeatureDef


# live reflection requires explicit operands defining plane and both retained result identities
@MakeDataClass(frozen=True, slots=True)
class BoundMirror(FeatureDef):
    BodySelectionId: str
    PlaneSelectionId: str
    OriginalBodyId: str
    ReflectedBodyId: str
    CountParameterId: str
    StitchParameterId: str
    IsCombine: bool = False

    # ambiguous operands and unsupported combine modes cannot represent this bounded mirror definition
    def __post_init__(self) -> None:
        Values = (
            self.BodySelectionId,
            self.PlaneSelectionId,
            self.OriginalBodyId,
            self.ReflectedBodyId,
            self.CountParameterId,
            self.StitchParameterId,
        )
        if any(type(Value) is not str or not Value.strip() for Value in Values):
            raise ValueError("mirror identities must be nonempty text")
        if len(set(Values)) != len(Values) or self.IsCombine is not False:
            raise ValueError("mirror requires distinct identities and separate bodies")
