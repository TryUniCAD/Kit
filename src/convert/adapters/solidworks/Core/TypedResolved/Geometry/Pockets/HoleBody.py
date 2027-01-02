from sys import float_info as FloatInfo

from convert.adapters.solidworks.Core.TypedResolved.Geometry.Pockets.PocketBody import (
    PocketBody,
)
from interchange.brep.Topology.BrepModel import BrepModel
from interchange.geometry.Models.Transform import KTransformIdentity
from interchange.geometry.Models.VectorSpace import SpaceVector
from interchange.Records.RecordTopology import TopologyCounts


# the selected upper face fixes the entrance and only a through hole can remove the lower cap disc
def HoleBody(
    BodyId: str,
    Width: float,
    Height: float,
    Thickness: float,
    Center: tuple[float, float],
    Diameter: float,
    BlindDepth: float | None,
) -> tuple[BrepModel, TopologyCounts, SpaceVector]:
    if type(BodyId) is not str or type(Center) is not tuple or len(Center) != 2:
        raise ValueError("A simple hole requires a body and one placement point")
    Lengths: tuple[float, ...] = (Width, Height, Thickness, *Center, Diameter)
    if BlindDepth is not None:
        Lengths = (*Lengths, BlindDepth)
    if any(
        type(Value) not in (int, float) or not 0.0 < Value <= FloatInfo.max
        for Value in Lengths
    ):
        raise ValueError("Simple hole dimensions must be finite positive millimetres")
    Corners = ((0.0, 0.0), (Width, 0.0), (Width, Height), (0.0, Height))
    return PocketBody(
        BodyId,
        KTransformIdentity,
        Corners,
        Thickness,
        Center,
        Diameter / 2.0,
        BlindDepth,
        FromUpper=True,
    )
