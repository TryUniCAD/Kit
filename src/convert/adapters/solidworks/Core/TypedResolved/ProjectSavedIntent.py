from collections.abc import Mapping
from dataclasses import replace as Replace

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Native import NativeModel
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeSpan import NativeNodeSpan
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
from convert.adapters.solidworks.Core.TypedResolved.ReadParents import ReadParents
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from convert.adapters.solidworks.Core.TypedResolved.SavedBody.ReadOutputAtom import (
    ReadOutputAtom,
)
from convert.adapters.solidworks.Core.TypedResolved.SizedSketch import SizedSketch
from interchange.Core.Common import FreezeMapping
from interchange.document.Models.DocumentModel import CadDocument
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Features.FeatureStep import FeatureStep
from interchange.geometry.Models.Sketch import ConstraintRef, Sketch


# native timeline identities must be integers before they can select an archive root
def OwnerId(Value: Sketch | FeatureStep) -> int:
    Owner = Value.attributes["native_object_id"]
    if type(Owner) is not int:
        raise ValueError("invalid feature identity")
    return Owner


# both configured output atoms must belong to separate producers with no consumed input atom
def StockIdentity(Producer: ArchiveNode, Member: Mapping[str, object]) -> int:
    OutputAtom = ReadOutputAtom(Producer)
    Fields = OutputAtom.FieldsValue
    Owner = NativeNodeId(Producer)
    Token = Fields["f140"]
    (Record,) = NativeRows(Producer.FieldsValue["f498"])
    if (
        Member["o"] is not OutputAtom
        or Fields["body_kind"] != 0
        or Fields["f130"] != Owner
        or Fields["f12c"] != Owner
        or type(Token) is not int
        or Token <= 0
        or Record["v"] != Token
        or ReadParents(OutputAtom)
    ):
        raise ValueError("ambiguous stock atom")
    return Token


# a profile radius is geometry unless the saved sketch actually owns a driving dimension
def ProfileCircle(Sketch: Sketch, Table: Mapping[str, object]) -> Sketch:
    (Entity,) = Sketch.entities
    (Relation,) = Sketch.constraints
    (ArcRecord,) = NativeRows(Table["arcs"])
    Fields = NativeRecord(ArcRecord["arc"])
    Dimensions = NativeRecord(Table["dims"])
    if (
        Sketch.parameter_ids
        or Entity.kind != "circle"
        or Relation.kind != "radius"
        or Relation.parameter_id is not None
        or Relation.attributes.get("native_code") is not None
        or Relation.references != (ConstraintRef(Entity.id),)
        or not Relation.driving
        or Relation.suppressed
        or Relation.attributes.get("native_references")
        != (f"{Sketch.attributes['native_object_id']}:profile:0",)
        or not 0 <= RequireScalar(Fields["fc8_s"]) < 2
        or Fields["fc8_s"] != Fields["fcc_s"]
        or Table["npoints"] != 2
        or Table["nlines"]
        or any(Value for FieldName, Value in Dimensions.items() if FieldName != "f118")
    ):
        raise ValueError("circle has additional saved intent")
    return Replace(Sketch, constraints=())


# explicit configuration ownership distinguishes a second solid from the timeline join heuristic
def StockDocument(
    Document: CadDocument,
    SourceLink: NativeLink,
    Nodes: Mapping[int, ArchiveNode],
    Steps: tuple[FeatureStep, ...],
) -> CadDocument:
    First, Second, CutStep = Steps
    FirstBoss, Other, Cutter = (Nodes[OwnerId(Operation)] for Operation in Steps)
    _ = RequireNative(FirstBoss, "moExtrusion_c")
    _ = RequireNative(Other, "moICE_c")
    _ = RequireNative(Cutter, "moICE_c")
    if (
        tuple(
            FeatureNode.FieldsValue["f810"]
            for FeatureNode in (FirstBoss, Other, Cutter)
        )
        != (-1, 0, 1)
        or not isinstance(CutStep.definition, ExtrudeFeature)
        or str(CutStep.definition.end_condition) != "through_all"
        or First.id not in CutStep.input_feature_ids
        or Second.id in CutStep.input_feature_ids
    ):
        raise ValueError("unqualified cut history")
    Profiles: list[ArchiveNode] = []
    for Operation, FeatureNode, Sketch in zip(
        Steps, (FirstBoss, Other, Cutter), Document.sketches, strict=True
    ):
        (Profile,) = ReadParents(FeatureNode)
        _ = RequireNative(Profile, "moProfileFeature_c")
        if (
            Operation.sketch_id != Sketch.id
            or Profile is not Nodes[OwnerId(Sketch)]
            or ReadNativeName(Profile) != Sketch.name
            or ReadNativeName(FeatureNode) != Operation.name
            or Operation.suppressed
            or Sketch.suppressed
        ):
            raise ValueError("operation and profile ownership differ")
        Profiles.append(Profile)
    Manager = NativeRecord(SourceLink.ConfigValue.RootValue.FieldsValue["fd88"])
    FirstMember, SecondMember = NativeRows(Manager["atoms"])
    FirstId, SecondId = StockIdentity(FirstBoss, FirstMember), StockIdentity(
        Other, SecondMember
    )
    (Selection,) = NativeRows(NativeRecord(Cutter.FieldsValue["f548"])["items"])
    BodyFields = RequireNative(Selection["o"]).FieldsValue
    (Reference,) = NativeRows(BodyFields["refs"])
    if BodyFields["f108"] != NativeNodeId(FirstBoss) or Reference["v"] != FirstId:
        raise ValueError("the cut does not select the first output")
    ProfileId = f"sldprt:feature:{NativeNodeId(Profiles[1])}"
    if (
        Manager["n6c"] != 2
        or FirstId == SecondId
        or Second.input_feature_ids != (First.id, ProfileId)
    ):
        raise ValueError("unsupported second body dependencies")
    Circle = ProfileCircle(
        Document.sketches[-1],
        RequireNative(Profiles[-1].FieldsValue["pd_f80"], "sgSketch").FieldsValue,
    )
    Independent = Replace(
        Second,
        input_feature_ids=(ProfileId,),
        attributes=FreezeMapping(
            {
                **Second.attributes,
                "native_dependencies": (NativeNodeId(Profiles[1]),),
                "native_output_atom": SecondId,
                "native_output_owner": NativeNodeSpan(
                    SourceLink, ReadOutputAtom(Other)
                ),
            }
        ),
    )
    return Replace(
        Document,
        sketches=(*Document.sketches[:-1], Circle),
        feature_timeline=tuple(
            Independent if Operation is Second else Operation
            for Operation in Document.feature_timeline
        ),
    )


# only corroborated typed owners can refine fallback constraints from the marker reader
def ProjectIntent(
    Document: CadDocument, Model: NativeModel, Archive: SldprtArchive
) -> CadDocument:
    Steps = tuple(
        Operation
        for Operation in Document.feature_timeline
        if Operation.operation is not None
    )
    Operations = tuple(str(Operation.operation) for Operation in Steps)
    Sized = (
        Operations == ("create",)
        and len(Document.sketches) == 1
        and len(Document.sketches[0].parameter_ids) == 2
        and tuple(
            Relation.kind
            for Relation in Document.sketches[0].constraints
            if Relation.parameter_id
        )
        == ("distance_x", "distance_y")
    )
    if not Sized and (
        Operations != ("create", "create", "cut")
        or len(Document.bodies) != 2
        or len(Document.sketches) != 3
    ):
        return Document
    try:
        SourceLink = ReadNativeLink(
            Archive, Model.active_configuration_id, ReadSource=True
        )
        if not SourceLink.ResolvedValue.ReportValue.get("completed"):
            return Document
        Nodes = IndexFeatures(SourceLink)
        if not Sized:
            return StockDocument(Document, SourceLink, Nodes, Steps)
        Sketch = Document.sketches[0]
        Profile = RequireNative(Nodes[OwnerId(Sketch)], "moProfileFeature_c")
        FirstBoss = RequireNative(Nodes[OwnerId(Steps[0])], "moExtrusion_c")
        (Parent,) = ReadParents(FirstBoss)
        if (
            Parent is not Profile
            or Steps[0].sketch_id != Sketch.id
            or ReadNativeName(Profile) != Sketch.name
            or Sketch.suppressed
            or Steps[0].suppressed
        ):
            return Document
        Table = RequireNative(Profile.FieldsValue["pd_f80"], "sgSketch")
        return Replace(
            Document, sketches=(SizedSketch(SourceLink, Document, Sketch, Table),)
        )
    except (ValueError, TypeError, KeyError, IndexError, OverflowError):
        return Document
