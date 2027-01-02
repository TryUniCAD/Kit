from pathlib import PureWindowsPath

from convert.adapters.solidworks.Container.Format import KPartSuffix
from convert.adapters.solidworks.SheetInventory.Edges.EdgeBlock import EdgeBlock
from convert.adapters.solidworks.SheetInventory.Edges.EdgeInventory import (
    EdgeInventory,
)
from convert.adapters.solidworks.SheetInventory.Edges.EdgeProjection import (
    EdgeProjection,
)
from convert.adapters.solidworks.SheetInventory.Edges.ReadBlocks import ReadBlocks
from convert.adapters.solidworks.SheetInventory.Edges.SheetEdge import SheetEdge
from convert.adapters.solidworks.SheetInventory.Edges.ViewEdges import ViewEdges
from convert.adapters.solidworks.SheetInventory.InspectSheets import OpenInventory
from convert.adapters.solidworks.SheetInventory.LinkedView import LinkedView
from convert.adapters.solidworks.SheetInventory.ModelPathKey import KPathLetters
from convert.adapters.solidworks.SheetInventory.Orientation.InspectRotation import (
    OpenRotation,
)
from convert.adapters.solidworks.SheetInventory.Orientation.OrientedView import (
    OrientedView,
)
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.geometry.Models.VectorSpace import SpaceVector

# model segments and their view labels share the same uncompressed native stream
KVertexStream = "Contents/VBLists"

# the supported projection allows a nanometre of rounding at the model box limits
KBoxTolerance = 1e-9


# a valid view name cannot bind a model prefix belonging to a different part
def BindEdgeBlock(Owner: LinkedView, Block: EdgeBlock) -> ViewEdges:
    Model = PureWindowsPath(Owner.View.ModelPath)
    Prefix, Delimiter, Instance = Block.ModelName.rpartition("-")
    if (
        Model.suffix.translate(KPathLetters) != KPartSuffix
        or not Delimiter
        or Model.stem.translate(KPathLetters) != Prefix.translate(KPathLetters)
        or not Instance.isascii()
        or not Instance.isdecimal()
        or Instance.startswith("0")
    ):
        raise ValueError("drawing edge model disagrees with the saved part reference")
    return ViewEdges(Owner, Block)


# exact names in the checked inventory bind each vertex section to a single saved model reference
def InspectEdges(Payload: bytes) -> EdgeInventory:
    Archive, Inventory = OpenInventory(Payload)
    Owners: dict[str, LinkedView] = {}
    for Sheet in Inventory.Sheets:
        for ModelView in Sheet.Views:
            if ModelView.NameValue in Owners:
                raise ValueError("drawing repeats a view name")
            Owners[ModelView.NameValue] = LinkedView(
                Sheet.SheetId, Sheet.NameValue, ModelView
            )
    if not Owners:
        raise ValueError("drawing edge inspection requires a model view")
    Blocks = ReadBlocks(Archive.Require(KVertexStream), set(Owners))
    return EdgeInventory(
        Inventory,
        tuple(BindEdgeBlock(Owners[Block.NameValue], Block) for Block in Blocks),
    )


# a vertex outside the saved model box cannot be projected using that display frame
def ProjectVertex(Frame: OrientedView, Point: SpaceVector) -> PlaneVector:
    Lower = Frame.Position.ModelMinimum
    Upper = Frame.Position.ModelMaximum
    if not (
        Lower.x - KBoxTolerance <= Point.x <= Upper.x + KBoxTolerance
        and Lower.y - KBoxTolerance <= Point.y <= Upper.y + KBoxTolerance
        and Lower.z - KBoxTolerance <= Point.z <= Upper.z + KBoxTolerance
    ):
        raise ValueError("drawing edge exceeds the saved model bounds")
    return Frame.Project(Point)


# the view label identifies the model edges but only a sole view can own the saved display transform
def ProjectEdges(Payload: bytes) -> EdgeProjection:
    Archive, Frame = OpenRotation(Payload)
    (Block,) = ReadBlocks(Archive.Require(KVertexStream), {Frame.Owner.View.NameValue})
    _ = BindEdgeBlock(Frame.Owner, Block)
    Segments = tuple(
        SheetEdge(
            ProjectVertex(Frame, Segment.Start), ProjectVertex(Frame, Segment.End)
        )
        for Segment in Block.Edges
    )
    return EdgeProjection(Frame, Block, Segments)
