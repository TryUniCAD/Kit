// SPDX-License-Identifier: MIT
using System;
using System.Collections.Generic;
using SolidWorks.Interop.sldworks;

public sealed partial class SolidWorksCapture
{
    void CloseAfterFailure(IModelDoc2 document,Exception failure)
    {
        try { Close(document); }
        catch(Exception cleanup) {
            var failures=failure.Data["document_cleanup_failures"] as List<string>;
            if(failures==null) {
                failures=new List<string>();
                failure.Data["document_cleanup_failures"]=failures;
            }
            failures.Add(cleanup.ToString());
            try { Console.Error.WriteLine("Document cleanup failure: "+cleanup); }
            catch(Exception diagnostic) { failures.Add("Document cleanup log failure: "+diagnostic); throw; }
            throw;
        }
    }
}
