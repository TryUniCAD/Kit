// SPDX-License-Identifier: MIT
using System;

public sealed partial class SolidWorksCapture
{
    static Target NativeCast<Target>(object Value)
    {
        return (Target)Value;
    }

    static Target NativeAs<Target>(object Value) where Target:class
    {
        return Value as Target;
    }
}
