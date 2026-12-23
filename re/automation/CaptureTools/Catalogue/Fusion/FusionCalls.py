# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


def CaptureValue(Value):
    if Value is None or type(Value) in (str, bool, int, float):
        return Value
    if isinstance(Value, (list, tuple)):
        return [CaptureValue(Item) for Item in Value]
    if isinstance(Value, dict):
        return {Name: CaptureValue(Item) for Name, Item in Value.items()}
    Result = {"type": Value.objectType}
    if hasattr(Value, "name"):
        Result["name"] = Value.name
    if all(hasattr(Value, Name) for Name in ("x", "y", "z")):
        Result["xyz_internal"] = [Value.x, Value.y, Value.z]
    if Value.objectType == "adsk::core::ValueInput":
        Result["value_type"] = Value.valueType
        if Value.valueType == 1:
            Result["real_value"] = Value.realValue
        else:
            Result["string_value"] = Value.stringValue
    if Value.objectType.endswith("::ObjectCollection"):
        Result["items"] = [
            CaptureValue(Value.item(Index)) for Index in range(Value.count)
        ]
    return Result


class FusionCalls:
    def __init__(self, Helper):
        self.Helper = Helper
        self.Core = Helper["adsk"].core
        self.Fusion = Helper["adsk"].fusion
        self.Trace = []

    def Call(self, Name, Method, *Arguments):
        Row = {"call": Name, "arguments": CaptureValue(Arguments)}
        self.Trace.append(Row)
        try:
            Result = Method(*Arguments)
            Row["returned"] = CaptureValue(Result)
        except Exception as Error:
            Row["error"] = str(Error)
            raise
        if Result is None or Result is False:
            raise RuntimeError(f"fusion rejected native authoring call {Name}")
        return Result

    def Set(self, Target, Name, Value):
        self.Trace.append(
            {
                "call": Target.objectType + "." + Name + "=",
                "target": CaptureValue(Target),
                "arguments": [CaptureValue(Value)],
            }
        )
        setattr(Target, Name, Value)

    def Value(self, Expression):
        return self.Call(
            "ValueInput.createByString", self.Core.ValueInput.createByString, Expression
        )

    def Point(self, X, Y, Z):
        return self.Call(
            "Point3D.create", self.Core.Point3D.create, X / 10, Y / 10, Z / 10
        )

    def Collection(self, *Entities):
        Values = self.Call("ObjectCollection.create", self.Core.ObjectCollection.create)
        for Entity in Entities:
            self.Call("ObjectCollection.add", Values.add, Entity)
        return Values
