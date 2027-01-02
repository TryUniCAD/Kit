from convert.adapters.solidworks.Archive.Construction.Part.Neutral.BlindPlan import (
    BlindPlan,
)
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Core.TypedResolved.ExtrudeOwner import ExtrudeOwner
from convert.adapters.solidworks.Core.TypedResolved.Lines.ReadLineLoop import (
    ReadLineLoop,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative


# an exact native regeneration must retain the stored metre coordinates before conversion for display
def ReadPocketBase(
    Linked: NativeLink, Model: NativeModel, BossValue: ExtrudeOwner, Filename: str
) -> BlindPlan:
    (Config,) = Model.configurations
    Outline = BossValue.ProfileValue
    Sketch = RequireNative(Outline.FieldsValue.get("pd_f80"), "sgSketch")
    Lines = ReadLineLoop(Sketch, Linked)
    Positions = tuple(
        NativeRecord(Lines.PointsValue[Segment.StartValue].FieldsValue.get("pos"))
        for Segment in Lines.LinesValue
    )
    Corners = tuple(
        (RequireScalar(Point.get("x")), RequireScalar(Point.get("y")))
        for Point in Positions
    )
    Across, Upward = zip(*Corners, strict=True)
    if (
        Config.configuration_id != 0
        or len(Corners) != 4
        or len(set(Across)) != 2
        or len(set(Upward)) != 2
        or any(
            Segment.EndValue != Lines.LinesValue[(Index + 1) % 4].StartValue
            for Index, Segment in enumerate(Lines.LinesValue)
        )
        or any(
            (Start[0] == Finish[0]) == (Start[1] == Finish[1])
            for Start, Finish in zip(Corners, (*Corners[1:], Corners[0]), strict=True)
        )
    ):
        raise ValueError("pocket stock requires one closed rectangular profile")
    BossId = NativeNodeId(BossValue.NodeValue)
    return BlindPlan(
        Filename,
        Config.name,
        "Front Plane",
        f"sldprt:sketch:{NativeNodeId(Outline)}",
        ReadNativeName(Outline),
        f"sldprt:feature:{BossId}",
        ReadNativeName(BossValue.NodeValue),
        f"sldprt:parameter:{BossId}:D1",
        "sldprt:body:1",
        Corners,
        RequireScalar(BossValue.DepthValue.DepthValue.native_value),
        max(Across) - min(Across),
        max(Upward) - min(Upward),
    )
