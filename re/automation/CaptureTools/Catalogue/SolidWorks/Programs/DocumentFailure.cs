// SPDX-License-Identifier: MIT
using System;
using System.Collections.Generic;
using SolidWorks.Interop.sldworks;

public sealed partial class SolidWorksCapture
{
    static bool IsDocumentCleanupCause(Exception failure)
    {
        if(failure is System.Runtime.InteropServices.COMException || failure is System.Runtime.InteropServices.InvalidComObjectException)
            return true;
        if(failure is System.IO.IOException || failure is UnauthorizedAccessException || failure is System.Security.SecurityException)
            return true;
        return failure is InvalidOperationException || failure is ArgumentException || failure is NotSupportedException;
    }

    static void RunDocumentCleanup(Action operation,Action<Exception> failed)
    {
        try { operation(); }
        catch(System.Runtime.InteropServices.COMException cleanup) { failed(cleanup); }
        catch(System.Runtime.InteropServices.InvalidComObjectException cleanup) { failed(cleanup); }
        catch(System.IO.IOException cleanup) { failed(cleanup); }
        catch(UnauthorizedAccessException cleanup) { failed(cleanup); }
        catch(System.Security.SecurityException cleanup) { failed(cleanup); }
        catch(InvalidOperationException cleanup) { failed(cleanup); }
        catch(ArgumentException cleanup) { failed(cleanup); }
        catch(NotSupportedException cleanup) { failed(cleanup); }
        catch(Exception cleanup) {
            if(cleanup.GetType().FullName!="System.Management.Automation.RuntimeException"
                || cleanup.InnerException==null || !IsDocumentCleanupCause(cleanup.InnerException)) throw;
            failed(cleanup);
        }
    }

    void CloseAfterFailure(IModelDoc2 document,Exception failure)
    {
        RunDocumentCleanup(()=>Close(document),cleanup=> {
            var failures=failure.Data["document_cleanup_failures"] as List<string>;
            if(failures==null) {
                failures=new List<string>();
                failure.Data["document_cleanup_failures"]=failures;
            }
            failures.Add(cleanup.ToString());
            try { Console.Error.WriteLine("Document cleanup failure: "+cleanup); }
            catch(System.IO.IOException diagnostic) { failures.Add("Document cleanup log failure: "+diagnostic); }
            catch(ObjectDisposedException diagnostic) { failures.Add("Document cleanup log failure: "+diagnostic); }
        });
    }
}
