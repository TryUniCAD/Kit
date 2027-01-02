from convert.adapters.Fusion.Native.Graph.ReadSavedClass import ReadSavedClass
from convert.adapters.Fusion.Native.Graph.CheckSavedScale import CheckSavedScale
from convert.adapters.Fusion.Native.Graph.DesignNames import DesignNames
from convert.adapters.Fusion.Native.Graph.NativeGraph import NativeGraph
from convert.adapters.Fusion.Native.Graph.NativeNode import NativeNode
from convert.adapters.Fusion.Native.Graph.ReadNames import ReadNames
from convert.Formats.Fusion.DocumentCodec.Model.DocumentModel import DocumentModel
from convert.Formats.Fusion.DocumentCodec.Vocabulary.NativeSchema import NativeSchema
from convert.Formats.Fusion.DocumentCodec.Records.NativeAuxiliary import (
    KAuxiliarySchemas,
)


# the graph operation needs a consistent construction rule so public document claims remain grounded in native records
def BuildGraph(Value: DocumentModel) -> NativeGraph:
    Catalog = {Entry.Value.ClassGuid.upper(): Entry for Entry in ReadNames()}
    Auxiliary = {Entry.ClassGuid.upper() for Entry in KAuxiliarySchemas}
    Nodes: dict[tuple[int, int], NativeNode] = {}
    Reflected: set[str] = set()
    for Segment in Value.Segments:
        Names = DesignNames(Segment)
        SegmentId = Segment.Metadata.Header.SegmentId
        for Record in Segment.Records:
            if not Record.IsPrimary:
                continue
            Groups = tuple(
                Group
                for ItemValue in Segment.Records
                if ItemValue.ObjectId == Record.ObjectId
                for Group in ItemValue.Groups
            )
            ClassGuid = Groups[0].ClassGuid.upper()
            Schema = ReadSavedClass(Segment.Metadata, Catalog, Groups)
            if Schema is not None:
                CheckSavedScale(Segment.Metadata, Schema, Groups)
                ClassName = Schema.NameValue
            elif ClassGuid in Names:
                ClassName = Names[ClassGuid]
                Reflected.add(ClassName)
            elif ClassGuid in Auxiliary and SegmentId != 0:
                ClassName = "VisualAnalysesBrowserEntry"
            else:
                raise ValueError(
                    f"Unknown native Fusion entity class {Groups[0].ClassGuid} "
                    + f"in segment {SegmentId}, object {Record.ObjectId}"
                )
            Nodes[(SegmentId, Record.ObjectId)] = NativeNode(
                SegmentId, Record.ObjectId, ClassName, Groups, Record.Frame
            )
    Bases = {
        Schema.NameValue: ClassBases(Schema, Catalog) for Schema in Catalog.values()
    }
    for ClassName in Reflected:
        _ = Bases.setdefault(ClassName, ())
    Bases["VisualAnalysesBrowserEntry"] = ("EntityEntry",)
    return NativeGraph(Nodes, Bases)


# class bases needs an explicit validity boundary so public document claims remain grounded in native records
def ClassBases(
    Value: NativeSchema, Catalog: dict[str, NativeSchema]
) -> tuple[str, ...]:
    Result: list[str] = []
    NextGuid = Value.Value.BaseGuid.upper()
    while NextGuid:
        Schema = Catalog.get(NextGuid)
        if Schema is None:
            break
        if Schema.NameValue in Result:
            raise ValueError("Cyclic native Fusion class inheritance")
        Result.append(Schema.NameValue)
        NextGuid = Schema.Value.BaseGuid.upper()
    return tuple(Result)
