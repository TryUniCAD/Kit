// SPDX-License-Identifier: MIT
using System;
using System.Collections.Generic;
using SolidWorks.Interop.sldworks;

public sealed partial class SolidWorksCapture
{
    static bool IsDocumentCleanupFailure(Exception failure)
    {
        if(failure is System.Runtime.InteropServices.COMException || failure is System.Runtime.InteropServices.InvalidComObjectException)
            return true;
        if(failure is System.IO.IOException || failure is UnauthorizedAccessException || failure is System.Security.SecurityException)
            return true;
        return failure is InvalidOperationException || failure is ArgumentException || failure is NotSupportedException;
    }

    void CloseAfterFailure(IModelDoc2 document,Exception failure)
    {
        try { Close(document); }
        catch(Exception cleanup) when (IsDocumentCleanupFailure(cleanup)) {
            var failures=failure.Data["document_cleanup_failures"] as List<string>;
            if(failures==null) {
                failures=new List<string>();
                failure.Data["document_cleanup_failures"]=failures;
            }
            failures.Add(cleanup.ToString());
            try { Console.Error.WriteLine("Document cleanup failure: "+cleanup); }
            catch(System.IO.IOException diagnostic) { failures.Add("Document cleanup log failure: "+diagnostic); }
            catch(ObjectDisposedException diagnostic) { failures.Add("Document cleanup log failure: "+diagnostic); }
        }
    }
}
