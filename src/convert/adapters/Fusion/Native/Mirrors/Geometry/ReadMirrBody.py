from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Mirrors.MirrorProof import MirrorProof
from convert.adapters.Fusion.Native.Graph.ExtrudeContext import ExtrudeContext
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.adapters.Fusion.Native.Graph.GraphChecks import (
    LinkedNodes,
    RequireFields,
    ResolveField,
    SameNodes,
    EmptyFields,
)
from convert.adapters.Fusion.Native.Graph.GraphValues import MappingItems, TextValue
from convert.adapters.Fusion.Native.Graph.IntegerValue import IntegerValue
from convert.Formats.Fusion.BrepCodec.Journal.JournalModel import JournalModel
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# the live serializer must bijectively bind the original and reflected identities to distinct history bodies
def ReadMirrBody(
    Model: DocumentModel,
    Graph: NativeGraph,
    Context: ExtrudeContext,
    Proof: MirrorProof,
) -> tuple[JournalModel, tuple[int, int]]:
    Bodies = ResolveField(Graph, Context.Component, "rBodies", "Bodies")
    Expected = (Context.BodyNode, Proof.Result)
    SameNodes(Expected, LinkedNodes(Graph, Bodies, "children"))
    SameNodes(Expected, LinkedNodes(Graph, Bodies, "groupChildren"))
    SameNodes(
        (Context.DcBody, Proof.Anchor), LinkedNodes(Graph, Context.Fragment, "dcBodies")
    )
    Serializer = ResolveField(Graph, Bodies, "rBRepSerializer", "BRepHistorySerializer")
    RequireFields(Serializer, {"rBodies": LocalRef(Bodies.ObjectId), "rBody": None})
    Mapping = MappingItems(Serializer.Fields["mapBodyId"])
    Handles = {
        IntegerValue(Value.Second): IntegerValue(Value.First) for Value in Mapping
    }
    if (
        len(Mapping) != 2
        or set(Handles) != {Value.ObjectId for Value in Expected}
        or len(set(Handles.values())) != 2
        or len(Model.Bodies) != 1
        or Model.Bodies[0].PartName
        != "Breps.BlobParts/" + TextValue(Serializer.Fields["partName"])
    ):
        raise ValueError("Mirror history serializer does not own both exact bodies")
    for Value in Expected:
        RequireFields(
            Value,
            {
                "rParent": LocalRef(Bodies.ObjectId),
                "rGroupParent": LocalRef(Bodies.ObjectId),
                "bodyType": 2,
                "rOwningDeriveFeature": None,
                "overriddenBody": None,
                "isVisible": True,
                "isSelectable": True,
                "opacity": 1.0,
                "rClientObject": None,
            },
        )
        EmptyFields(
            Value,
            (
                "faceVisualMaterialByAttrTagID",
                "overriddenToOverridingId",
                "overridingToOverriddenId",
            ),
        )
    History = Model.Bodies[0].History
    if not isinstance(History, JournalModel):
        raise ValueError("Mirror requires a fully typed history journal")
    return History, (Handles[Context.BodyNode.ObjectId], Handles[Proof.Result.ObjectId])
