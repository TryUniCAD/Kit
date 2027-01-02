from interchange.Features.Mirrors.Topology.CheckMirrorTopo import CheckMirrorTopo
from interchange.geometry.Models.Selection import Selection
from interchange.Records.RecordParameter import Parameter
from interchange.Features.FeatureStep import FeatureStep
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.Mirrors.BoundMirror import BoundMirror
from interchange.Features.Mirrors.GetMirrorValues import GetMirrorValues


# neutral round trips must preserve exact body lineage live controls and the defining plane rather than accepting decorative mirror labels
def MirrorGraphErrs(
    Feature: FeatureStep,
    Document: CadDocument,
    Features: dict[str, FeatureStep],
    Parameters: dict[str, Parameter],
    Selections: dict[str, Selection],
) -> tuple[str, ...]:
    Definition = Feature.definition
    if not isinstance(Definition, BoundMirror):
        return ()
    try:
        GetMirrorValues(Feature, Definition, Parameters, Selections)
        Producers = tuple(
            Features[Identity]
            for Identity in Feature.input_feature_ids
            if Identity in Features
            and Definition.OriginalBodyId in Features[Identity].OutputBodyIds
            and Features[Identity].order < Feature.order
        )
        if len(Producers) != 1:
            raise ValueError("mirror needs one exact prior source body producer")
        Source = Selections[Definition.BodySelectionId]
        if (
            len(Source.path) != 1
            or Source.path[0].entity_kind != "body"
            or Source.path[0].entity_id != Definition.OriginalBodyId
            or Source.query.get("source_feature_id") != Producers[0].id
        ):
            raise ValueError("mirror input does not select its exact live source body")
        if Feature.OutputBodyIds != (
            Definition.OriginalBodyId,
            Definition.ReflectedBodyId,
        ):
            raise ValueError(
                "mirror output identities do not preserve both distinct results"
            )
        Bodies = {Value.id: Value for Value in Document.bodies}
        if any(
            Identity not in Bodies or Bodies[Identity].final_feature_id != Feature.id
            for Identity in Feature.OutputBodyIds
        ):
            raise ValueError(
                "mirror result bodies do not belong to their exact final feature"
            )
        if (
            Document.brep is None
            and Document.metadata.get("kit.omitted_brep") is not True
        ):
            raise ValueError("mirror requires fully resolved dual body topology")
        CheckMirrorTopo(Document, Definition)
    except (ValueError, KeyError) as Error:
        return (f"mirror {Feature.id} is invalid: {Error}",)
    return ()
