from dataclasses import dataclass as DataClass
from math import isfinite as IsFinite

from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.SheetInventory.LinkedView import LinkedView
from convert.adapters.solidworks.SheetInventory.Orientation.ViewTransform import (
    ViewTransform,
)
from convert.adapters.solidworks.SheetInventory.Placement.ViewPosition import (
    ViewPosition,
)
from convert.adapters.solidworks.SheetInventory.SheetInventory import SheetInventory
from interchange.geometry.Models.VectorPlane import PlaneVector
from interchange.geometry.Models.VectorSpace import SpaceVector

# the saved point transform skips multiplication inside the native unit scale tolerance
KScaleLimit = 1e-8


# the sheet scale can differ from the view scale even in a drawing with one model view
@DataClass(frozen=True, slots=True)
class OrientedView:
    Inventory: SheetInventory
    Owner: LinkedView
    Position: ViewPosition
    Transform: ViewTransform

    # the native matrix stores the two sheet axes in columns and the display position locates the model centre
    def Project(self, Point: SpaceVector) -> PlaneVector:
        Center = self.Position.ModelCenter
        Matrix = self.Transform.Matrix
        if type(Point) is not SpaceVector:
            raise ValueError("drawing projection needs a model point in metres")
        try:
            Local = (
                RequireScalar(Point.x) - Center.x,
                RequireScalar(Point.y) - Center.y,
                RequireScalar(Point.z) - Center.z,
            )
        except (OverflowError, TypeError) as Error:
            raise ValueError(
                "drawing projection needs finite numeric coordinates"
            ) from Error
        Right, Upper = (
            sum(Matrix[AxisIndex][Index] * Local[AxisIndex] for AxisIndex in range(3))
            for Index in (0, 1)
        )
        Scale = self.Position.Scale
        if abs(Scale - 1.0) <= KScaleLimit:
            Scale = 1.0
        SheetX = self.Position.CenterX + Scale * Right
        SheetY = self.Position.CenterY + Scale * Upper
        if not IsFinite(SheetX) or not IsFinite(SheetY):
            raise ValueError("drawing projection needs finite sheet coordinates")
        return PlaneVector(SheetX, SheetY)
