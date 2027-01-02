from convert.adapters.solidworks.Core.Records.ReadFaceOwner import (
    KFaceMarker,
    ReadFaceOwner,
)


# delete face keeps the selected face owners while excluding the copied boundary references
def DeleteFaceRefs(DataValue: bytes) -> list[int]:
    Owners: list[int] = []
    Marker = DataValue.find(KFaceMarker)
    while Marker >= 0:
        FaceValue = ReadFaceOwner(DataValue, Marker - 22)
        if FaceValue is None:
            return []
        Owner, EndValue = FaceValue
        Owners.append(Owner)
        Marker = DataValue.find(KFaceMarker, EndValue)
    return Owners
