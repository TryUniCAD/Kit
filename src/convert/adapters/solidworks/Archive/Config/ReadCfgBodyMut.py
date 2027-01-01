from convert.adapters.solidworks.Archive.Bodies.BodyContext import BodyContext
from convert.adapters.solidworks.Archive.Bodies.ReadBodyMut import ReadBodyMut
from convert.adapters.solidworks.Archive.Config.Link.CheckPartRoot import CheckPartRoot
from convert.adapters.solidworks.Archive.Config.Members.BindFacePartMut import (
    BindFacePartMut,
)
from convert.adapters.solidworks.Archive.Config.Members.CfgMemberTypes import (
    KSketchBlockClass,
)
from convert.adapters.solidworks.Archive.Config.Members.CheckBlockOwner import (
    CheckBlockOwner,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Reading.GraphReader import GraphReader


# the native root must be admitted before any configuration section fields execute
def ReadCfgBodyMut(
    ContextValue: BodyContext, ReaderValue: GraphReader, NodeValue: ArchiveNode
) -> None:
    if NodeValue.StartOffset == 0:
        CheckPartRoot(ReaderValue, NodeValue)
        ContextValue.PartRootValue = NodeValue
    BindFacePartMut(ContextValue, NodeValue)
    ReadBodyMut(ContextValue, ReaderValue, NodeValue)
    if NodeValue.ClassValue == KSketchBlockClass:
        CheckBlockOwner(NodeValue, RequireEmpty=False)
