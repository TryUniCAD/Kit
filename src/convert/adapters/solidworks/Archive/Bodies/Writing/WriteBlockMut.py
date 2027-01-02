from convert.Geometry.Parasolid import EncodePartData
from convert.adapters.solidworks.Archive.Bodies.BodyUnsupported import BodyUnsupported
from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField
from convert.adapters.solidworks.Archive.Bodies.ReadScopeValue import ReadScopeValue
from convert.adapters.solidworks.Archive.Bodies.WriteFrame import WriteFrame
from convert.adapters.solidworks.Archive.Scalars.EncodeScalar import EncodeScalar


# a carried source block has no generated transmit text so only constructed kernel bodies may be emitted
def WriteBlockMut(FrameValue: WriteFrame, RuleValue: NativeField) -> None:
    TransmitData = ReadScopeValue(FrameValue.ScopeValue, RuleValue.NameValue)
    if type(TransmitData) is not bytes:
        raise BodyUnsupported("embedded kernel body requires generated transmit bytes")
    BodyData = EncodePartData(TransmitData)
    FrameValue.WriterValue.OutputValue.extend(
        EncodeScalar(len(BodyData) + 1, "i32") + EncodeScalar(0, "u8") + BodyData
    )
