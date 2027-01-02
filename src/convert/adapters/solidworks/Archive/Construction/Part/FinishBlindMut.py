from convert.adapters.solidworks.Archive.Construction.Blind.BlindEndInput import (
    BlindEndInput,
)
from convert.adapters.solidworks.Archive.Construction.Configuration.SetCfgStampMut import (
    SetCfgStampMut,
)
from convert.adapters.solidworks.Archive.Construction.Dimensions.DimensionGraph import (
    DimensionGraph,
)
from convert.adapters.solidworks.Archive.Construction.Part.Equations.BindWidthMut import (
    BindWidthMut,
)
from convert.adapters.solidworks.Archive.Construction.Extrusion.CutGraph import CutGraph
from convert.adapters.solidworks.Archive.Construction.Extrusion.MakeBlindMut import (
    MakeBlindMut,
)
from convert.adapters.solidworks.Archive.Construction.Metadata.KeywordDim import (
    KeywordDim,
)
from convert.adapters.solidworks.Archive.Construction.Nodes.PersistentIds import (
    PersistentIds,
)
from convert.adapters.solidworks.Archive.Construction.OffsetPlane.OffsetGraph import (
    OffsetGraph,
)
from convert.adapters.solidworks.Archive.Construction.Part.EmitPartStreams import (
    EmitPartStreams,
)
from convert.adapters.solidworks.Archive.Construction.Part.MakePartHeaders import (
    MakePartHeaders,
)
from convert.adapters.solidworks.Archive.Construction.Part.Neutral.PartPlan import (
    KBuildPlan,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartBuildInput import (
    PartBuildInput,
)
from convert.adapters.solidworks.Archive.Construction.Part.PartCandidate import (
    PartCandidate,
)
from convert.adapters.solidworks.Archive.Construction.Pockets.MakePartCutMut import (
    MakePartCutMut,
)
from convert.adapters.solidworks.Archive.Construction.Pockets.Neutral.PocketPlan import (
    PocketPlan,
)
from convert.adapters.solidworks.Archive.Construction.Profile.ProfileGraph import (
    ProfileGraph,
)
from convert.adapters.solidworks.Archive.Construction.System.PartSystem import (
    PartSystem,
)
from convert.adapters.solidworks.Archive.Definition.Construction.MakePartDef import (
    MakePartDef,
)
from convert.adapters.solidworks.Container.Container import BuildSldprt


# plain and constrained profiles must share the same remaining boss allocation headers linked serializers and complete container construction
def FinishBlindMut(
    SystemValue: PartSystem,
    ProfileValue: ProfileGraph,
    InputValue: PartBuildInput,
    PlanValue: KBuildPlan,
    Allocator: PersistentIds,
    SketchDims: tuple[KeywordDim, ...] = (),
    *,
    WidthDriver: DimensionGraph | None = None,
    OffsetValue: OffsetGraph | None = None,
    PocketValue: PocketPlan | None = None,
) -> PartCandidate:
    if PocketValue is not None and (
        PocketValue.BossValue is not PlanValue
        or WidthDriver is not None
        or OffsetValue is not None
        or SketchDims
    ):
        raise ValueError("a pocket must use its own plain stock profile and depth")
    BossValue = MakeBlindMut(
        PlanValue.FeatureName,
        SystemValue.RootValue,
        ProfileValue,
        BlindEndInput(PlanValue.DepthValue, PlanValue.IsReversed, 19000),
        InputValue.TargetValue,
        Allocator,
        InputValue.DesignIntent,
        InputValue.SelectedLeader,
    )
    if WidthDriver is not None:
        BindWidthMut(SystemValue.RootValue, WidthDriver, BossValue.DimensionsValue[0])
    CutValue: CutGraph | None = None
    CutSketchDims: tuple[KeywordDim, ...] = ()
    if PocketValue is not None:
        CutValue, CutSketchDims = MakePartCutMut(
            SystemValue, InputValue, PocketValue, Allocator
        )
    SetCfgStampMut(SystemValue.ConfigValues[0], Allocator)
    HeadersValue = MakePartHeaders(SystemValue, InputValue, Allocator)
    DefinitionValue = MakePartDef(InputValue.DefinitionValue, InputValue.DensityValue)
    FeatureValues = (
        *SystemValue.FeatureValues,
        ProfileValue.ProfileValue,
        BossValue.FeatureValue,
    )
    StreamsValue, ConfigValue, ResolvedValue = EmitPartStreams(
        SystemValue,
        FeatureValues,
        HeadersValue,
        DefinitionValue,
        InputValue,
        PlanValue,
        SketchDims,
        OffsetValue=OffsetValue,
        CutValue=CutValue,
        CutSketchDims=CutSketchDims,
    )
    BytesValue = BuildSldprt(StreamsValue, FormatVersion=4)
    return PartCandidate(
        SystemValue,
        ProfileValue,
        BossValue,
        HeadersValue[0],
        HeadersValue[1],
        HeadersValue[2],
        DefinitionValue,
        ConfigValue,
        ResolvedValue,
        StreamsValue,
        BytesValue,
        PlanValue,
        CutValue,
    )
