from math import copysign as CopySign, hypot as Hypot

from pytest import mark as MarkTests

from interchange.Enums.EnumValues import ParameterRole
from interchange.Features.FeatureExtrude import ExtrudeFeature
from interchange.Features.FeatureKinds import ChamferFeature
from tests.Convert.Solidworks.EdgeChamfers.MakeChmfDoc import KChmfCases
from tests.Convert.Solidworks.PartConversion.BlockSolids.AssertBlock import (
    AssertBlock,
    ReadBlock,
)
from tests.Convert.Solidworks.PartConversion.BlockSolids.MakeBlockInput import (
    MakeBlockInput,
)
from tests.Convert.Solidworks.WidthDepth.MakeEqDoc import KSizedCases


# identical measured dimensions can come from independent depth or a live equation linked to the sketch width
@MarkTests.parametrize("Index", range(len(KSizedCases)))
def TestSizedBlock(Index: int) -> None:
    _, Width, Height, Driver = KSizedCases[Index]
    Depth = Width / 2 if Driver is None else Driver
    Payload, _, _ = MakeBlockInput(False, Index)
    Document = ReadBlock(Payload)
    (Owner,) = (
        StepValue
        for StepValue in Document.feature_timeline
        if StepValue.id == Document.bodies[0].final_feature_id
    )
    assert isinstance(Owner.definition, ExtrudeFeature)
    assert Owner.sketch_id == Document.sketches[0].id
    WidthParam, _, DepthParam = Document.parameters
    assert DepthParam.owner_id == Owner.id
    if Driver is None:
        assert DepthParam.role == ParameterRole.KDerived
        assert DepthParam.expression is not None
        assert DepthParam.expression.parameter_ids == (WidthParam.id,)
    else:
        assert (
            DepthParam.role == ParameterRole.KDriving and DepthParam.expression is None
        )
    AssertBlock(
        Document,
        (0.0, 0.0, 0.0),
        (Width, Height, Depth),
        Width * Height * Depth,
        2 * (Width * Height + Width * Depth + Height * Depth),
        (Width / 2, Height / 2, Depth / 2),
    )


# subtracting a triangular prism checks the signed setbacks and mass independently of the swept polygon
@MarkTests.parametrize("Index", range(len(KChmfCases)))
def TestBevelBlock(Index: int) -> None:
    Request = KChmfCases[Index]
    LeftEdge, Bottom, Right, Upper = Request.CornersValue
    Width, Height, Depth = Right - LeftEdge, Upper - Bottom, Request.DepthValue
    Middle = ((LeftEdge + Right) / 2, (Bottom + Upper) / 2, Depth / 2)
    EdgePoint, FacePoint = Request.PicksValue
    (Along,) = (Coord for Coord in range(3) if EdgePoint[Coord] == Middle[Coord])
    Length = (Width, Height, Depth)[Along]
    First, Other = Request.SetbacksValue[0], Request.SetbacksValue[-1]
    Shifts = tuple(
        (
            0.0
            if Coord == Along
            else CopySign(
                First if FacePoint[Coord] == EdgePoint[Coord] else Other,
                Middle[Coord] - EdgePoint[Coord],
            )
        )
        for Coord in range(3)
    )
    Removed = First * Other * Length / 2
    Volume = Width * Height * Depth - Removed
    Center = tuple(
        Origin + (Origin - Station - Shift / 3) * Removed / Volume
        for Origin, Station, Shift in zip(Middle, EdgePoint, Shifts, strict=True)
    )
    AreaValue = 2 * (Width * Height + Width * Depth + Height * Depth)
    AreaValue -= First * Other + (First + Other - Hypot(First, Other)) * Length
    Payload, _, _ = MakeBlockInput(True, Index)
    Document = ReadBlock(Payload)
    Steps = {Entry.id: Entry for Entry in Document.feature_timeline}
    Owner = Steps[Document.bodies[0].final_feature_id]
    assert isinstance(Owner.definition, ChamferFeature)
    (StockId,) = Owner.input_feature_ids
    assert isinstance(Steps[StockId].definition, ExtrudeFeature)
    assert Steps[StockId].sketch_id == Document.sketches[0].id
    AssertBlock(
        Document,
        (LeftEdge, Bottom, 0.0),
        (Right, Upper, Depth),
        Volume,
        AreaValue,
        Center,
        Shifts,
    )
