# A fixed path component still triggers the Combine query

Expected: `Path.Combine` with a normalized directory and a fixed relative filename cannot replace the directory with a rooted later component.

Observed: [PR #529 C# job 145859297355](https://github.com/TryUniCAD/Kit/actions/runs/47579055031/job/145859297355) reported `cs/path-combine` at the telemetry writer even though its later component is the literal `open-attempts.jsonl`. The [upstream query](https://github.com/github/codeql/blob/main/csharp/ql/src/Bad%20Practices/PathCombine.ql) selects calls by the method identity. The finding alone does not establish that this fixed component is rooted.

Keep the complete scanner gate. For this fixed filename, normalize the directory first and append one directory separator after trimming trailing separator characters. Preserve filesystem roots and the existing hashed mutex identity. Do not replace the operation with `Path.Join` on the Windows PowerShell 5.1 path, whose .NET Framework lacks that API. Existing real-process telemetry compatibility still checks complete concurrent records, failure propagation and document cleanup; a fresh complete scan remains required.
