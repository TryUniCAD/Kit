import json as JsonTools
from pathlib import Path
from typing import cast

from ObjectMap import ObjectMap
from Runtime.Scoped.ReadScopeReport import ReadScopeReport
from Validate import ValidateReport


# malformed or interrupted continuations must never replace validated reports or erase findings from earlier attempts
def StoreReadReport(ReportPath: Path, IsSuccess: bool) -> None:
    Context = ObjectMap(JsonTools.loads(Path("ReviewInput/Context.json").read_text()))
    Candidate = ReadScopeReport(
        Context, "model_returned" if IsSuccess else "interrupted", ReportPath
    )
    if Candidate is None:
        return
    TargetPath = Path("ReviewOutput/Report.json")
    Previous = ReadScopeReport(Context, "retained", TargetPath)
    if Previous is not None:
        Findings = cast(list[object], Candidate["findings"])
        Candidate["findings"] = cast(list[object], Previous["findings"]) + [
            Finding
            for Finding in Findings
            if Finding not in cast(list[object], Previous["findings"])
        ]
    Validated = ValidateReport(Candidate, Context)
    StagedPath = TargetPath.with_name("ValidatedReport.json")
    _ = StagedPath.write_text(JsonTools.dumps(Validated))
    _ = StagedPath.replace(TargetPath)
