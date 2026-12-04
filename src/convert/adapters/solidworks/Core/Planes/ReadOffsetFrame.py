from math import isclose as IsClose

from convert.adapters.solidworks.Archive.Construction.Geometry.FrameXform import (
    FrameXform,
)
from convert.adapters.solidworks.Archive.Construction.Geometry.PlaneFrame import (
    PlaneFrame,
)
from convert.adapters.solidworks.Archive.Construction.PlanarMates.ReadDatumFrame import (
    ReadDatumFrame,
)
from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Assembly.PlanarMates.ReadPlane import ReadVector
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from interchange.geometry.Models.Transform import Transform
from interchange.geometry.Models.VectorSpace import SpaceVector


# complete inverse placement corroborates a positive source control without assigning meaning to unknown flags
def ReadOffsetFrame(
    Geometry: ArchiveNode, Parent: ArchiveNode, Parameter: ArchiveNode
) -> Transform:
    Fields = Geometry.FieldsValue
    if any(
        Fields.get(FieldName) != Value
        for FieldName, Value in (
            ("f48", None),
            ("f50", 0),
            ("f54", 1),
            ("f58", 2),
            ("f5c", 5),
            ("f60", 0),
            ("f64", 0),
            ("f68", None),
            ("f70", None),
            ("f78", None),
            ("fa0", 0),
            ("fa4", 1),
            ("fb4", 0),
            ("has_fa8", 0),
            ("old_e5", 0),
        )
    ):
        raise ValueError(
            "offset plane construction flags are outside the measured domain"
        )
    Frame, AxisValue = ReadDatumFrame(Parent)
    if AxisValue != 3 or Frame != PlaneFrame(
        (0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)
    ):
        raise ValueError(
            "offset plane parent frame is outside the measured principal domain"
        )
    Value = RequireScalar(Parameter.FieldsValue.get("f58"))
    if Value <= 0:
        raise ValueError("offset plane sign domain is unqualified")
    Derived = PlaneFrame(
        (
            Frame.OriginValue[0] + Value * Frame.NormalValue[0],
            Frame.OriginValue[1] + Value * Frame.NormalValue[1],
            Frame.OriginValue[2] + Value * Frame.NormalValue[2],
        ),
        Frame.AxisU,
        Frame.AxisV,
        Frame.NormalValue,
    )
    Expected = FrameXform(Derived)
    Actual = NativeRecord(Fields.get("f20"))
    Wrapper = NativeRecord(Fields.get("f90"))
    if (
        Expected.keys() != Actual.keys()
        or any(
            not IsClose(
                RequireScalar(Actual[FieldName]),
                RequireScalar(Number),
                rel_tol=0,
                abs_tol=1e-12,
            )
            for FieldName, Number in Expected.items()
        )
        or any(
            not IsClose(First, Second, rel_tol=0, abs_tol=1e-12)
            for First, Second in zip(
                ReadVector(Fields.get("root")), Derived.OriginValue
            )
        )
        or ReadVector(Fields.get("normal")) != Derived.NormalValue
        or NativeRecord(Wrapper.get("f100")) != FrameXform(Frame)
        or ReadVector(Wrapper.get("fd0")) != Frame.OriginValue
        or ReadVector(Wrapper.get("f188")) != Frame.OriginValue
        or ReadVector(Wrapper.get("fe8")) != Frame.NormalValue
    ):
        raise ValueError(
            "offset live source control contradicts complete parent or inverse placement"
        )
    return Transform(
        SpaceVector(*(Number * 1000 for Number in Derived.OriginValue)),
        SpaceVector(*Derived.AxisU),
        SpaceVector(*Derived.AxisV),
        SpaceVector(*Derived.NormalValue),
    )
