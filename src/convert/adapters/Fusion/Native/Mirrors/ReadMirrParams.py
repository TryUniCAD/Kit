from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import NumberValue, TextValue
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Parameters.ReadParameters import ProjectParam
from convert.adapters.Fusion.Native.Rectangle.RectSketchProof import RectSketchProof
from convert.adapters.Fusion.Native.Mirrors.ReadMirrCount import ReadMirrCount
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef
from interchange.Records.RecordParameter import Parameter


# every factor and source parameter retains its exact native owner allocation value and supported live dependency
def ReadMirrParams(
    Graph: NativeGraph,
    Context: ExtrudeContext,
    MirrorValue: NativeNode,
    Rectangle: RectSketchProof,
    Count: NativeNode,
    Stitch: NativeNode,
) -> tuple[Parameter, ...]:
    Table = ResolveField(Graph, Context.Component, "rParameterTable", "ParameterTable")
    Params = LinkedNodes(Graph, Table, "children")
    SameNodes(Params, Graph.ByClass("Parameter"))
    Catalog = {TextValue(Value.Fields["userName"]): Value for Value in Params}
    if len(Catalog) != len(Params) or "" in Catalog:
        raise ValueError("Native Mirror parameter names are empty or repeated")
    Bindings = (*Rectangle.Bindings, Context.Along, Context.Taper, Count, Stitch)
    SameNodes(
        Bindings,
        (*Graph.ByClass("DcDoubleParameter"), *Graph.ByClass("DcIntParameter")),
    )
    Owners = (Context.SketchFeature,) * 2 + (Context.Extrude,) * 2 + (MirrorValue,) * 2
    NativeOwners: dict[str, NativeNode] = {}
    for Binding, Owner in zip(Bindings, Owners, strict=True):
        Param = ResolveField(Graph, Binding, "parameter", "Parameter")
        RequireFields(
            Binding,
            {
                "rrOwnerFeature": LocalRef(Owner.ObjectId),
                "rParentFeature": LocalRef(Owner.ObjectId),
                "isActive": True,
                "isEdited": False,
                "isEliminated": False,
                "rGroupRepresentative": None,
            },
        )
        RequireFields(
            Param,
            {
                "dcParameter": LocalRef(Binding.ObjectId),
                "rParent": LocalRef(Table.ObjectId),
            },
        )
        if NumberValue(Param.Fields["value"]) != NumberValue(Binding.Fields["value"]):
            raise ValueError("Native Mirror binding and driving parameter differ")
        NativeOwners[Param.Identity] = Owner
    Indices = tuple(IntegerValue(Value.Fields["rparamId"]) for Value in Bindings)
    if (
        len(set(Indices)) != len(Indices)
        or min(Indices) <= 0
        or max(Indices) != IntegerValue(Context.Fragment.Fields["nextParamId"])
    ):
        raise ValueError("Native Mirror binding allocation is incomplete")
    if (
        NumberValue(Context.Along.Fields["value"]) <= 0
        or NumberValue(Context.Taper.Fields["value"]) != 0
    ):
        raise ValueError("Native Mirror source extrusion is not positive and untapered")
    for Param in Params:
        RequireFields(Param, {"rParent": LocalRef(Table.ObjectId)})
    return tuple(
        (
            ReadMirrCount(Value, NativeOwners[Value.Identity])
            if Value.Fields["unit"] == ""
            else ProjectParam(Value, Catalog, NativeOwners.get(Value.Identity))
        )
        for Value in Params
    )
