from json import dumps as DumpRecord
from pathlib import Path as FilePath
from sys import addaudithook as AddAuditHook

from convert import open_document as OpenDocument
from tests.Convert.Solidworks.Assembly.NestedInputs import KFolder, KPinList


# an isolated hook observes only the resolved sibling file during the public parent read
def MeasureOpens(Source: FilePath, Target: FilePath) -> None:
    Reads: list[str] = []

    # directory scans and module imports must never count as a second component read
    def TrackFile(EventName: str, Arguments: tuple[object, ...]) -> None:
        if EventName == "open" and isinstance(Arguments[0], str):
            if FilePath(Arguments[0]) == Target:
                Reads.append(Arguments[0])

    AddAuditHook(TrackFile)
    Parent = OpenDocument(
        Source,
        source_format="solidworks.sldasm",
        include_brep=False,
        include_tessellation=False,
    )
    Assembly = Parent.assembly
    assert Assembly is not None
    (Child,) = (
        Entry.document
        for Entry in Assembly.documents
        if Entry.document.assembly is not None
    )
    Nested = Child.assembly
    assert Nested is not None
    print(
        DumpRecord(
            {
                "opens": len(Reads),
                "parent": Parent.source.sha256,
                "child": Child.source.sha256,
                "parent_counts": (len(Assembly.mates), len(Assembly.mate_entities)),
                "child_counts": (len(Nested.mates), len(Nested.mate_entities)),
            }
        )
    )


if __name__ == "__main__":
    MeasureOpens(KFolder / KPinList[0][0], (KFolder / KPinList[1][0]).resolve())
