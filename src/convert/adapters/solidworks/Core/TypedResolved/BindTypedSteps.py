from collections.abc import Mapping
from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.Native import (
    KRefSupportSource,
    NativeModel,
    NativeOperation,
    NativeSketch,
)
from convert.adapters.solidworks.Core.TypedResolved.Chamfers.BindChamfer import (
    BindChamfer,
)
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.adapters.solidworks.Core.TypedResolved.Lines.BindLineLoop import (
    BindLineLoop,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.ReadDensity import ReadDensity
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from convert.adapters.solidworks.Core.TypedResolved.Shells.BindShell import BindShell
from convert.adapters.solidworks.Core.TypedResolved.StockBodies.ReadStockScope import (
    ReadStockScope,
)
from convert.adapters.solidworks.Core.TypedResolved.Sweeps.BindSweeps import BindSweeps


# a cache free history takes its supports ends and body scope from the linked feature records
def BindTypedSteps(Model: NativeModel, LinkValue: NativeLink) -> NativeModel:
    NodesValue = IndexFeatures(LinkValue)
    PlaneIds = {Plane.object_id for Plane in Model.planes}
    Model = ReplaceValue(
        Model,
        sketches=tuple(
            BindSupport(SketchValue, NodesValue, PlaneIds, LinkValue)
            for SketchValue in Model.sketches
        ),
    )
    Operations = tuple(
        BindShell(
            BindChamfer(BindThrough(Operation, NodesValue), Model, NodesValue),
            Model,
            NodesValue,
        )
        for Operation in Model.operations
    )
    Model = BindSweeps(Model, NodesValue, LinkValue)
    Bound = ReplaceValue(Model, operations=Operations)
    return ReplaceValue(
        Bound,
        StockBodies=ReadStockScope(Bound, LinkValue, NodesValue),
        Density=ReadDensity(LinkValue),
        operations=tuple(
            (
                ReplaceValue(Operation, creates_base_body=Operation.kind == "join")
                if Index == 0
                else Operation
            )
            for Index, Operation in enumerate(Operations)
        ),
    )


# the stored plane reference decides the support because every generated sketch has the same byte prefix
def BindSupport(
    SketchValue: NativeSketch,
    NodesValue: Mapping[int, ArchiveNode],
    PlaneIds: set[int],
    LinkValue: NativeLink,
) -> NativeSketch:
    Profile = RequireNative(NodesValue[SketchValue.object_id], "moProfileFeature_c")
    Reference = RequireNative(Profile.FieldsValue.get("pd_f78"), "moCompRefPlane_c")
    PlaneId = NativeRecord(Reference.FieldsValue.get("ff0")).get("f00")
    if type(PlaneId) is not int or PlaneId not in PlaneIds:
        raise ValueError("the typed profile has no matching public support plane")
    Placed = ReplaceValue(
        SketchValue,
        support_plane_id=PlaneId,
        support_source=KRefSupportSource,
        unframed_support_plane_id=None,
    )
    if Placed.constraints or Placed.dimensions:
        return Placed
    return BindLineLoop(Placed, Profile, LinkValue) or Placed


# a through all cut stores no depth and names each body that it can change
def BindThrough(
    Operation: NativeOperation, NodesValue: Mapping[int, ArchiveNode]
) -> NativeOperation:
    if Operation.kind != "cut":
        return Operation
    Fields = NodesValue[Operation.object_id].FieldsValue
    EndValue = RequireNative(Fields.get("f818"), "moEndSpec_c").FieldsValue
    if (EndValue.get("f0c"), EndValue.get("f10")) != (1, 0) or EndValue.get(
        "f18"
    ) is not None:
        return Operation
    Bodies = NativeRows(NativeRecord(Fields.get("f548")).get("items"))
    Producers = tuple(
        RequireNative(BodyValue.get("o"), "moCompSolidBody_c").FieldsValue.get("f108")
        for BodyValue in Bodies
    )
    if (
        Operation.profile_id is None
        or not Producers
        or any(Producer not in NodesValue for Producer in Producers)
    ):
        raise ValueError("a through cut requires its profile and its selected bodies")
    Direction = EndValue["f8c"]
    if type(Direction) is not int:
        raise ValueError("a through cut requires its stored direction code")
    return ReplaceValue(
        Operation,
        length_mm=None,
        termination_code=1,
        direction_code=Direction,
        dependencies=(
            *(Producer for Producer in Producers if isinstance(Producer, int)),
            Operation.profile_id,
        ),
    )
