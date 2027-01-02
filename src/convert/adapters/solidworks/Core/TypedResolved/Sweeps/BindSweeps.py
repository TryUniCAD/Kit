from collections.abc import Mapping
from dataclasses import replace as ReplaceValue

from convert.adapters.solidworks.Archive.Objects.ArchiveNode import ArchiveNode
from convert.adapters.solidworks.Core.Native import NativeModel, NativeSketch
from convert.adapters.solidworks.Core.TypedResolved.Curves.ReadTypedArc import (
    ReadTypedArc,
)
from convert.adapters.solidworks.Core.TypedResolved.Curves.ReadTypedCurve import (
    ReadTypedCurve,
)
from convert.adapters.solidworks.Core.TypedResolved.NativeLink import NativeLink
from convert.adapters.solidworks.Core.TypedResolved.NativeRecord import NativeRecord
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative
from convert.adapters.solidworks.Core.TypedResolved.Sweeps.SweepLinks import SweepLinks


# the saved curve picks name both sketches so neither role depends on tree order
def BindSweeps(
    Model: NativeModel, NodesValue: Mapping[int, ArchiveNode], LinkValue: NativeLink
) -> NativeModel:
    Links = {
        Feature.object_id: ReadSweepLinks(NodesValue[Feature.object_id].FieldsValue)
        for Feature in Model.features
        if Feature.class_name == "moSweep_c"
    }
    if not Links:
        return Model
    Curves = {
        Value
        for LinkRow in Links.values()
        for Value in (LinkRow.SectionId, LinkRow.PathId)
    }
    if not Curves <= {Sketch.object_id for Sketch in Model.sketches}:
        raise ValueError("a sweep pick does not name an available sketch")
    return ReplaceValue(
        Model,
        features=tuple(
            (
                ReplaceValue(
                    Feature,
                    Sweep=ReplaceValue(
                        Links[Feature.object_id],
                        MakesFirstBody=len(Links) == 1 and not Model.operations,
                    ),
                )
                if Feature.object_id in Links
                else Feature
            )
            for Feature in Model.features
        ),
        sketches=tuple(
            (
                BindSweepCurve(Sketch, NodesValue[Sketch.object_id], LinkValue)
                if Sketch.object_id in Curves
                else Sketch
            )
            for Sketch in Model.sketches
        ),
    )


# an ordinary sweep has one section and one path contact and no guide curve
def ReadSweepLinks(Fields: Mapping[str, object]) -> SweepLinks:
    (SectionRow,), (PathRow,), GuideRows = (
        NativeRows(NativeRecord(Fields.get(NameValue)).get("items"))
        for NameValue in ("f820_2c0", "f820_2e0", "f820_300")
    )
    if GuideRows:
        raise ValueError("a guided sweep has no typed neutral definition")
    Contact = RequireNative(PathRow.get("o"), "moWireContact_c")
    SectionId, PathId = (
        ReadCurveOwner(CurveValue)
        for CurveValue in (SectionRow.get("o"), Contact.FieldsValue.get("fe8"))
    )
    if SectionId == PathId:
        raise ValueError("a sweep needs separate section and path sketches")
    return SweepLinks(SectionId, PathId, False)


# a whole sketch pick stores the sketch feature number in its component reference
def ReadCurveOwner(CurveValue: object) -> int:
    Reference = RequireNative(CurveValue, "moGeneralCurveRef_w")
    Profile = RequireNative(Reference.FieldsValue.get("f58"), "moCompProfile_c")
    OwnerId = NativeRecord(Profile.FieldsValue.get("ff0")).get("f00")
    if type(OwnerId) is not int:
        raise ValueError("a sweep pick has no sketch number")
    return OwnerId


# closed sections and open paths use different typed records for the same sketch table
def BindSweepCurve(
    Sketch: NativeSketch, Profile: ArchiveNode, LinkValue: NativeLink
) -> NativeSketch:
    SketchNode = RequireNative(Profile.FieldsValue.get("pd_f80"), "sgSketch")
    try:
        return ReplaceValue(Sketch, TypedCurve=ReadTypedCurve(SketchNode, LinkValue))
    except (KeyError, TypeError, ValueError):
        try:
            return ReplaceValue(Sketch, TypedArc=ReadTypedArc(SketchNode, LinkValue))
        except (KeyError, TypeError, ValueError):
            return Sketch
