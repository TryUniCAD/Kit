from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    EmptyFields,
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import MappingItems
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# pattern mode count and reciprocal occurrence identities must agree before a mirror is interpreted
def CheckMirrData(
    Graph: NativeGraph,
    Feature: NativeNode,
    Pattern: NativeNode,
    Count: NativeNode,
    Stitch: NativeNode,
) -> None:
    RequireFields(
        Pattern,
        {
            "Combine": False,
            "computeOption": 2,
            "computeType": 2,
            "countUMax": -1,
            "extengType": True,
            "rDcFeature": LocalRef(Feature.ObjectId),
        },
    )
    EmptyFields(
        Pattern,
        (
            "additionalAffectedBodies",
            "cachedDcCIs",
            "cachedWorkGeometriesByOccTagId",
            "suppressedOccIds",
        ),
    )
    Occurs = LinkedNodes(Graph, Pattern, "patternOccurrences")
    SameNodes(Occurs, Graph.ByClass("DcPatternBodyOccurrence"))
    if len(Occurs) != 2 or tuple(Value.Fields["occTagId"] for Value in Occurs) != (
        1,
        2,
    ):
        raise ValueError(
            "Mirror must retain original and reflected pattern occurrences"
        )
    for Value in Occurs:
        RequireFields(Value, {"rPatternData": LocalRef(Pattern.ObjectId)})
    Operations = MappingItems(Pattern.Fields["occOperationIdsMap"])
    if len(Operations) != 1 or Operations[0].First != Occurs[1].Fields["occTagId"]:
        raise ValueError("Mirror operation map does not own its reflected occurrence")
    RequireFields(Count, {"value": 2, "isRoundToNearestInt": True})
    Source = ResolveField(Graph, Feature, "rPatternSource", "DcPatternSource")
    RequireFields(Source, {"patternFeature": LocalRef(Feature.ObjectId)})
    EmptyFields(Source, ("adjacentFaceCaches",))
    EmptyFields(Feature, ("cachedDcBodies", "removedBodies", "targetDataRefs"))
    RequireFields(
        Feature,
        {
            "associationId": "00000000-0000-0000-0000-000000000000",
            "bLockedForTimelineReorder": False,
            "bLockedForTimelineRoll": False,
        },
    )
