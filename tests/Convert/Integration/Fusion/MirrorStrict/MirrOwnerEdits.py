from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.GraphChecks import ResolveField
from convert.adapters.Fusion.Native.Mirrors.SelectMirror import SelectMirror
from convert.Formats.Fusion.EntityCodec.Model.ValueTypes import KEntityValue
from convert.Formats.Fusion.SegmentCodec.Features.Model.LocalRef import LocalRef


# source and owner contradictions retain valid native field types while targeting exact live mirror entities
def MirrOwnerEdits(
    Graph: NativeGraph, Fault: str
) -> tuple[tuple[int, str, KEntityValue], ...]:
    Context, Feature = SelectMirror(Graph)
    Pattern = ResolveField(Graph, Feature, "rPatternBaseData", "DcMirrorPatternData")
    if Fault == "owner":
        NodeValue = Graph.ByClass("DcBody")[1]
        Edits: tuple[tuple[int, str, KEntityValue], ...] = (
            (NodeValue.ObjectId, "rOwnFeature", LocalRef(Context.Extrude.ObjectId)),
        )
    elif Fault == "plane":
        Backend = Graph.ByClass("EntityDataRef")[1]
        Recipe = ResolveField(Graph, Backend, "rRecipe", "EntityRecipe")
        Edits = (
            (Recipe.ObjectId, "m_entityId", Graph.ByClass("WorkPlane")[0].ObjectId),
        )
    elif Fault == "source":
        Edits = ((Pattern.ObjectId, "rSourceRef", Pattern.Fields["rRefPlaneDataRef"]),)
    elif Fault == "occurrence":
        Edits = ((Graph.ByClass("DcPatternBodyOccurrence")[1].ObjectId, "occTagId", 1),)
    elif Fault == "binding":
        Binding = ResolveField(
            Graph, Pattern, "mirrorStitchTolerance", "DcDoubleParameter"
        )
        Edits = ((Binding.ObjectId, "value", 0.002),)
    elif Fault == "status":
        Status = ResolveField(Graph, Feature, "status", "DcStatus")
        Edits = ((Status.ObjectId, "statusType", 1),)
    elif Fault == "dynamic":
        Update = ResolveField(Graph, Feature, "rDynamicUpdateData", "DynamicUpdateData")
        Edits = ((Update.ObjectId, "rOwnerNode", LocalRef(Context.Extrude.ObjectId)),)
    else:
        Edits = ((Feature.ObjectId, "startModelHS", Feature.Fields["endModelHS"]),)
    return Edits
