from convert.Geometry.Parasolid import DecodeBrepModel, DecodePartData, NativeId
from convert.adapters.solidworks.Archive.Partition.CheckXmtAttrs import CheckXmtAttrs
from convert.adapters.solidworks.Archive.Partition.CheckXmtGraph import CheckXmtGraph
from convert.adapters.solidworks.Archive.Partition.ReadActiveNodes import (
    ReadActiveNodes,
)
from convert.adapters.solidworks.Archive.Partition.ReadHistMarks import ReadHistMarks
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.Thin.ThinBody import ThinBody
from convert.adapters.solidworks.Core.Thin.ThinSource import ThinSource
from convert.adapters.solidworks.Core.TypedResolved.NativeNodeId import NativeNodeId
from convert.adapters.solidworks.Core.TypedResolved.SavedBody.CheckBodyTags import (
    CheckBodyTags,
)
from convert.adapters.solidworks.Core.TypedResolved.SavedBody.ReadBodyAttrs import (
    ReadBodyAttrs,
)
from convert.adapters.solidworks.Core.TypedResolved.SavedBody.ReadBodyFaces import (
    ReadBodyFaces,
)
from convert.adapters.solidworks.Core.TypedResolved.SavedBody.ReadMgrAtom import (
    ReadMgrAtom,
)
from convert.adapters.solidworks.Core.TypedResolved.SavedBody.ReadOutputAtom import (
    ReadOutputAtom,
)
from convert.adapters.solidworks.Core.TypedResolved.SavedBody.ReadSavedBlindBody import (
    ReadWorldBody,
)
from interchange.Records.RecordProvenance import ProvenanceSpan


# thin body attribution requires the actual output atom and complete matching kernel custody
def ReadThinBody(Archive: SldprtArchive, Source: ThinSource) -> ThinBody:
    LinkValue = Source.LinkValue
    AtomValue = ReadMgrAtom(LinkValue)
    Identity = NativeNodeId(Source.FeatureValue)
    if ReadOutputAtom(Source.FeatureValue) is not AtomValue:
        raise ValueError("thin output does not alias the actual configured atom")
    Fields = AtomValue.FieldsValue
    AtomId = Fields.get("f140")
    if (
        type(AtomId) is not int
        or AtomId <= 0
        or Fields.get("f12c") != Identity
        or Fields.get("f130") != Identity
    ):
        raise ValueError("thin configured atom has another producer or modifier")
    Stream = LinkValue.ConfigName + "-Partition"
    Payload = Archive.require(Stream)
    Parts = DecodePartData(Payload, Stream)
    if tuple(Value.kind for Value in Parts) != ("partition", "deltas"):
        raise ValueError("thin body history envelope differs")
    Nodes = ReadActiveNodes(Parts[0].data)
    CheckXmtGraph(Nodes)
    _ = ReadHistMarks(Parts[1].data, Nodes)
    BodyValue = ReadWorldBody(Nodes)
    CheckXmtAttrs(Nodes, BodyValue)
    CheckBodyTags(AtomValue, Identity, Nodes, ReadBodyAttrs(Nodes, BodyValue))
    Faces = ReadBodyFaces(Nodes, BodyValue, 6)
    if set(Faces) != {
        Value.IndexValue for Value in Nodes.values() if Value.KindValue == 14
    }:
        raise ValueError("thin source body does not own every face")
    Geometry = DecodeBrepModel(Parts[0].data)
    Start, Finish = AtomValue.StartOffset, AtomValue.EndOffset
    if (
        Geometry is None
        or {Value.id for Value in Geometry.faces}
        != {NativeId("face", Index + 1) for Index in Faces}
        or Start is None
        or Finish is None
        or not 0 <= Start < Finish <= len(Archive.require(LinkValue.ConfigName))
    ):
        raise ValueError("thin source body has no exact face roster or atom span")
    return ThinBody(
        Identity,
        AtomId,
        BodyValue.IndexValue,
        Geometry,
        (
            ProvenanceSpan(
                LinkValue.ConfigName, Start, Finish - Start, "typed-native-body-atom"
            ),
            ProvenanceSpan(Stream, 0, len(Payload), "native-body-partition"),
        ),
    )
