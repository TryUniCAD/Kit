from copy import deepcopy as DeepCopy
from pathlib import Path as FilePath
from xml.etree.ElementTree import Element

from convert.adapters.solidworks.Assembly.Assembly import Elements, XmlRoot
from convert.adapters.solidworks.Container.Container import BuildSldprt, SldprtArchive
from convert.adapters.solidworks.Container.Format import KComponentTreeStream
from convert.adapters.solidworks.Core.Native import EncodeNativeXml
from interchange.document.Models.DocumentModel import AssemblyData
from interchange.Records.RecordProvenance import ProvenanceSpan
from tests.Convert.Solidworks.Assembly.NestedInputs import KPinList


# change only the final matching label inside its own mate record without shifting any later offsets
def RedirectMateMut(
    Streams: dict[str, bytes], Record: ProvenanceSpan, Before: str, After: str
) -> None:
    Stream = Record.stream.rsplit("::", 1)[-1]
    Original = Streams[Stream]
    Start = Record.offset
    Finish = Start + Record.length
    Prefix, Found, Suffix = Original[Start:Finish].rpartition(Before.encode("utf-16le"))
    Replacement = After.encode("utf-16le")
    assert Found and Found != Replacement and len(Found) == len(Replacement)
    Streams[Stream] = (
        Original[:Start] + Prefix + Replacement + Suffix + Original[Finish:]
    )


# the two trees must agree on each new feature even though their local object ids differ
def AddMateAlias(
    TreeValue: Element, OwnerId: str, FeatureId: str, Alias: str, Reference: int
) -> None:
    (Owner,) = (
        Model for Model in Elements(TreeValue, "swModel") if Model.get("id") == OwnerId
    )
    (Original,) = (
        Entry
        for Entry in Elements(Owner, "swReference")
        if Entry.get("swID") == FeatureId
    )
    NewFeature = str(2147483647 - Reference)
    assert all(Entry.get("swID") != NewFeature for Entry in TreeValue.iter())
    Highest = max(
        int(Entry.attrib["id"])
        for Entry in TreeValue.iter()
        if Entry.get("id", "").isdecimal()
    )
    Added = DeepCopy(Original)
    Added.set("id", str(Highest + 1))
    Added.set("swID", NewFeature)
    Added.set("swName", Alias)
    Added.set("swReferenceNumber", str(Reference))
    Owner.append(Added)


# a second numbered sibling makes just the new bare child label ambiguous after owner mapping succeeds
def StageAlias(Source: FilePath, Baseline: AssemblyData, Reference: int) -> str:
    Entity = next(
        Entry
        for Entry in reversed(Baseline.mate_entities)
        if Entry.owner_definition_id != Baseline.root_definition_id
        and len(Entry.instance_path) == 1
    )
    Target = next(
        Entry for Entry in Baseline.instances if Entry.id == Entity.instance_path[0]
    )
    Owner = Baseline.definition(Entity.owner_definition_id)
    Segment = Entity.attributes["component_path"]
    assert isinstance(Segment, str) and Entity.provenance is not None
    NameValue, AssemblyName = Segment.split("@")
    Alias = "X" * (len(NameValue.encode("utf-16le")) // 2)
    Changed = f"{Alias}@{AssemblyName}"
    Child = Source.with_name(KPinList[1][0])
    for Staged in (Source, Child):
        Payload = Staged.read_bytes()
        Streams = SldprtArchive.from_bytes(Payload).streams
        TreeValue = XmlRoot(Streams[KComponentTreeStream])
        OwnerId = str(Owner.attributes["native_object_id"])
        if Staged == Child:
            OwnerId = Elements(TreeValue, "swConfiguration")[0].attrib["swModelRef"]
            if Reference == 1:
                RedirectMateMut(Streams, Entity.provenance.spans[0], Segment, Changed)
        AddMateAlias(
            TreeValue,
            OwnerId,
            str(Target.attributes["native_feature_id"]),
            Alias,
            Reference,
        )
        Streams[KComponentTreeStream] = EncodeNativeXml(TreeValue)
        _ = Staged.write_bytes(BuildSldprt(Streams, Template=Payload))
    return Changed
