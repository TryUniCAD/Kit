# PowerShell cannot bind this COM object to a typed interface argument

## Expectation

A COM interface returned by a compiled C# attachment method should pass directly to another compiled method taking the same interop interface.

## Observed behavior

The first public catalogue desktop sample at combined revision `5788a2d1b54de2b0f1085cfc8897115ebb04f7b1` attached owned native processes, then PowerShell rejected `RunRetainedBatch(ISldWorks, ...)` before authoring. Its binder reported that `System.__ComObject` could not convert to `SolidWorks.Interop.sldworks.ISldWorks`. Static C# compilation had passed. The first capture attempt failed after 22.295 seconds; no case qualified. The bounded controller retry preserved subsequent failed attempts and cleanup receipts.

## Workaround

Match the existing catalogue entrypoints: accept `object` at the PowerShell boundary, cast to `ISldWorks` inside the compiled C# method, and explicitly reject a missing interface. Keep PID and held creation-time checks around attachment. Compile-only verification cannot establish that the COM binder accepts a runtime call. A fresh parent-owned native sample remains required.
