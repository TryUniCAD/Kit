from convert.adapters.solidworks.Archive.Construction.Part.PartCandidate import (
    PartCandidate,
)
from convert.adapters.solidworks.Archive.Resolved.WriteResolMut import WriteResolMut
from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
from convert.adapters.solidworks.Assembly.PlanarMates.GraphValue import (
    FieldInt,
    RequireNode,
    RequireRecord,
)
from convert.adapters.solidworks.Container.Format import KResolvedFeaturesStream
from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows


# only the resolved stream may change so the independent sketch transform and keyword witnesses stay fixed
def OffResolved(Prepared: PartCandidate) -> bytes:
    Linked = Prepared.ResolvedValue
    Payload, _ = WriteResolMut(
        Linked.RootsValue,
        Linked.ExtraFields,
        Linked.VersionValue,
        Prepared.ConfigValue.MapValue,
        Linked.ContextValue,
    )
    return Payload


# changing an actual typed selection or parameter avoids mistaking an unrelated copy of the length for its owner
def AlterOffMut(Prepared: PartCandidate, Change: str) -> bytes:
    Original = Prepared.StreamsValue[KResolvedFeaturesStream]
    assert OffResolved(Prepared) == Original
    Plane = Prepared.SystemValue.FeatureValues[-1]
    Datum = RequireNode(Plane.FieldsValue["f6f8"], "moFaceRefPlnData_c")
    if Change == "support":
        Wrapper = RequireRecord(Datum.FieldsValue["f90"])
        Parent = RequireNode(Wrapper["f58"], "moCompRefPlane_c")
        BaseId = FieldInt(RequireRecord(Parent.FieldsValue["ff0"]), "f00")
        Profile = Prepared.ProfileValue.ProfileValue
        Picked = RequireNode(Profile.FieldsValue["pd_f78"], "moCompRefPlane_c")
        Identity = RequireRecord(Picked.FieldsValue["ff0"])
        assert FieldInt(Identity, "f00") != BaseId
        Picked.FieldsValue["ff0"] = {**Identity, "f00": BaseId}
    else:
        assert Change == "distance"
        Display = RequireNode(Datum.FieldsValue["f98"], "moDisplayDistanceDim_c")
        (Entry,) = NativeRows(Display.FieldsValue["f850"])
        Handle = RequireNode(Entry["o"], "moFeatureDimHandle_c")
        Length = RequireNode(Handle.FieldsValue["ff0"], "ParallelPlaneDistanceDim_c")
        Driver = RequireNode(Length.FieldsValue["f28"], "moLengthParameter_c")
        Driver.FieldsValue["f58"] = 2 * RequireScalar(Driver.FieldsValue["f58"])
    Result = OffResolved(Prepared)
    assert Result != Original and len(Result) == len(Original)
    return Result
