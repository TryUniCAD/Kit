from dataclasses import replace as ReplaceValue
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.Revolves.Projection.BindRevParams import (
    BindRevParams,
)
from convert.adapters.solidworks.Core.TypedResolved.Revolves.Projection.BindRevStep import (
    BindRevStep,
)
from convert.adapters.solidworks.Core.TypedResolved.Revolves.Projection.BindRevSupport import (
    BindRevSupport,
)
from convert.adapters.solidworks.Core.TypedResolved.Revolves.Projection.MakeRevSelect import (
    MakeRevSelect,
)
from convert.adapters.solidworks.Core.TypedResolved.Revolves.RevolveOwner import (
    RevolveOwner,
)
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument


# changing the plane must also rebind the sketch timeline step and the final body to the verified graph
def ApplyRevDoc(
    Document: CadDocument, LinkValue: NativeLink, Owner: RevolveOwner
) -> CadDocument:
    (BodyValue,) = Document.bodies
    SketchValue, PlaneId = BindRevSupport(Document, Owner)
    FeatureId = f"sldprt:feature:{NativeNodeId(Owner.NodeValue)}"
    SketchId = f"sldprt:feature:{NativeNodeId(Owner.ProfileValue)}"
    (Feature,) = (Entry for Entry in Document.feature_timeline if Entry.id == FeatureId)
    (Profile,) = (Entry for Entry in Document.feature_timeline if Entry.id == SketchId)
    if (
        Document.selections
        or BodyValue.final_feature_id != Feature.id
        or Profile.sketch_id != SketchValue.id
        or Feature.suppressed
        or Feature.configuration_states
    ):
        raise ValueError("unresolved generated revolution owners")
    Selection = MakeRevSelect(LinkValue, Owner)
    Angular = BindRevStep(Feature, Owner, LinkValue, Selection)
    Bound = ReplaceValue(Profile, input_feature_ids=(PlaneId,))
    Steps = {Angular.id: Angular, Bound.id: Bound}
    Attributes = FreezeMapping(
        {**BodyValue.attributes, "native_object_id": NativeNodeId(Owner.NodeValue)}
    )
    return ReplaceValue(
        Document,
        sketches=(SketchValue,),
        parameters=BindRevParams(Document.parameters, Owner),
        selections=(Selection,),
        feature_timeline=tuple(
            Steps.get(Entry.id, Entry) for Entry in Document.feature_timeline
        ),
        bodies=(
            ReplaceValue(
                BodyValue,
                name=Angular.name,
                provenance=Angular.provenance,
                attributes=Attributes,
            ),
        ),
    )
