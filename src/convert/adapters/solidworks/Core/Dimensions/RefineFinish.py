from convert.adapters.solidworks.Core.Dimensions.ReadFinishDim import ReadFinishDim
from convert.adapters.solidworks.Core.Dimensions.ChamferMode import BindFinishAngle
from convert.adapters.solidworks.Core.LinearDisplay import LinearDisplay
from convert.adapters.solidworks.Core.NativeScalar import NativeScalar

from convert.adapters.solidworks.Core.NativeDimension import NativeDimension

# measured feature layouts separate finish distances from unrelated saved lengths
KFinishLayouts = {
    ("shell", "moShell_c"): ("thickness", 56),
    ("chamfer", "Chamfer_c"): ("distance", 584),
}


# finish records qualify their dimension copies by owning class and field kind
def RefineFinish(
    Dimensions: tuple[NativeDimension, ...],
    Owned: tuple[NativeScalar, ...],
    Display: LinearDisplay,
    RecordData: bytes,
    FeatureStart: int,
    NativeStream: str,
    Layout: tuple[str, int],
) -> tuple[NativeDimension, ...]:
    KindValue, MirrorDelta = Layout
    Candidates = [Entry for Entry in Dimensions if Entry.name == "D1"]
    Scalars = [Entry for Entry in Owned if Entry.name == "D1"]
    if len(Candidates) != 1 or len(Scalars) != 1 or Candidates[0].kind != KindValue:
        return Dimensions
    Refined = ReadFinishDim(
        Candidates[0],
        Scalars[0],
        RecordData,
        FeatureStart,
        MirrorDelta,
        Display,
        NativeStream,
    )
    return tuple(
        (
            Refined
            if Entry is Candidates[0]
            else BindFinishAngle(Entry, Owned, NativeStream)
        )
        for Entry in Dimensions
    )


# a known finish layout without corroboration stays native instead of publishing a rounded measurement
def FinishLength(
    FeatureKind: str,
    ClassName: str,
    Dimensions: tuple[NativeDimension, ...],
    NativeStream: str,
) -> float | None:
    FeatureKind = FeatureKind.casefold()
    if FeatureKind not in {"chamfer", "shell"}:
        return None
    KindValue = "distance" if FeatureKind == "chamfer" else "thickness"
    Candidates = [Entry for Entry in Dimensions if Entry.kind == KindValue]
    if len(Candidates) != 1:
        return None
    Dimension = Candidates[0]
    if (
        FeatureKind,
        ClassName,
    ) in KFinishLayouts and Dimension.native_stream != NativeStream:
        return None
    return Dimension.value_mm
