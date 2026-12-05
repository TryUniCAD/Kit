from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# saved api attributes are historical user annotations and never supply current move parameters or geometry
def ReadMoveAttrs(
    Graph: NativeGraph,
) -> tuple[tuple[NativeNode, ...], tuple[dict[str, object], ...]]:
    RootValue = Graph.OneClass("APIAttributeAssetRoot")
    Collection = Graph.OneClass("APIAttributes")
    OwnerValue = Graph.OneClass("APIAssetAttributeOwner")
    Lookup = Graph.OneClass("APIAttributeLookupTable")
    if (
        RootValue.Fields
        or RootValue.Frame.RootId != "APIAttributeDocRoot"
        or RootValue.Frame.Subjects is not None
    ):
        raise ValueError("Native Move api attribute root is unsupported")
    Metadata = tuple(
        (Value.FieldName, Value.TypeName, Value.Value, Value.ElementName)
        for Value in RootValue.Frame.Metadata or ()
    )
    if Metadata != (
        ("APIAttributes", "StrongRefMetaType", LocalRef(Collection.ObjectId), ""),
    ):
        raise ValueError("Native Move api attribute root does not own its collection")
    if (
        set(Collection.Fields) != {"parent", "owners"}
        or set(OwnerValue.Fields) != {"parent", "owningRootEntityName", "attributes"}
        or set(Lookup.Fields) != {"attributes"}
    ):
        raise ValueError(
            "Native Move api annotation containers have unsupported members"
        )
    RequireFields(Collection, {"parent": LocalRef(RootValue.ObjectId)})
    SameNodes(LinkedNodes(Graph, Collection, "owners"), (OwnerValue,))
    RequireFields(
        OwnerValue,
        {
            "parent": LocalRef(Collection.ObjectId),
            "owningRootEntityName": RootValue.Frame.RootId,
        },
    )
    Attributes = LinkedNodes(Graph, OwnerValue, "attributes")
    SameNodes(Attributes, Graph.ByClass("APIAttribute"))
    if not 1 <= len(Attributes) <= 64 or LinkedNodes(Graph, Lookup, "attributes"):
        raise ValueError("Native Move api attribute inventory is unsupported")
    if (
        Lookup.Frame.RootId != "APIAttributeLookupTable"
        or Lookup.Frame.Subjects is not None
        or Lookup.Frame.Metadata is not None
    ):
        raise ValueError("Native Move api attribute lookup ownership is unsupported")
    for NodeValue in (Collection, OwnerValue, *Attributes):
        if (
            NodeValue.Frame.RootId
            or NodeValue.Frame.Subjects is not None
            or NodeValue.Frame.Metadata is not None
        ):
            raise ValueError(
                "Native Move api annotation has an unqualified observer frame"
            )
    Records = tuple(ReadMoveAttr(Value, OwnerValue) for Value in Attributes)
    if len({(Value["group"], Value["name"]) for Value in Records}) != len(Records):
        raise ValueError("Native Move api attribute names are repeated")
    return (RootValue, Collection, OwnerValue, *Attributes, Lookup), Records


# the complete annotation record retains each typed text field and its reciprocal owner without interpreting an authored ledger
def ReadMoveAttr(Value: NativeNode, OwnerValue: NativeNode) -> dict[str, object]:
    Fields = Value.Fields
    if set(Fields) != {"group", "name", "value", "isCopied", "owner"}:
        raise ValueError("Native Move api annotation has unsupported members")
    RequireFields(Value, {"owner": LocalRef(OwnerValue.ObjectId)})
    for FieldName in ("group", "name", "value"):
        TextValue = Fields[FieldName]
        if not isinstance(TextValue, str) or len(TextValue) > (
            1048576 if FieldName == "value" else 1024
        ):
            raise ValueError("Native Move api annotation text is invalid or oversized")
        if FieldName != "value" and not TextValue:
            raise ValueError("Native Move api annotation name is empty")
    if type(Fields["isCopied"]) is not bool:
        raise ValueError("Native Move api annotation copy flag is not boolean")
    return {
        "native_id": Value.ObjectId,
        "owner_id": OwnerValue.ObjectId,
        "group": Fields["group"],
        "name": Fields["name"],
        "value": Fields["value"],
        "copied": Fields["isCopied"],
    }
