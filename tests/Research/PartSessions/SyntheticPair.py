from hashlib import sha256 as HashBytes
from json import dumps as DumpJson, loads as LoadJson
from pathlib import Path as FilePath
from typing import cast as CastValue

from tests.Research.PartSessions.RetainPair import RetainPair

# adjacent synthetic windows ticks distinguish process order even beyond floating point precision
KEditorStart = "windows:134450000000000000"


# synthetic process and save records exercise the current protocol without inventing new native measurements
def SyntheticPair(
    TmpPath: FilePath,
    ReopenStart: str | None = "windows:134450000000000002",
    ReusePid: bool = False,
) -> tuple[str, ...]:
    Options = RetainPair(TmpPath)
    for Folder, Started in (("Case02", KEditorStart), ("Case03", ReopenStart)):
        if Started is None:
            continue
        Session = TmpPath / Folder
        Request = Session / "request.json"
        Response = Session / "response.json"
        InputData = CastValue(dict[str, object], LoadJson(Request.read_bytes()))
        InputData["part_evidence"] = True
        _ = Request.write_text(DumpJson(InputData), encoding="utf-8")
        Output = CastValue(dict[str, object], LoadJson(Response.read_bytes()))
        Exited = (
            "windows:134450000000000001"
            if Folder == "Case02"
            else "windows:134450000000000003"
        )
        Output.update(
            process_start=Started, process_end=Exited, exit_code=0, exit_observed=True
        )
        if ReusePid:
            Output["pid"] = 8128
        if Folder == "Case02":
            (Change,) = CastValue(list[dict[str, object]], Output["edits"])
            Payload = (Session / "edit-0.SLDPRT").read_bytes()
            Change.update(
                save_status=[True, 0, 0], saved_sha256=HashBytes(Payload).hexdigest()
            )
            Status = {
                Field: Change[Field] for Field in ("saved", "parameter", "save_status")
            }
            Status["nonce"] = Output["nonce"]
            _ = (Session / "save-0.json").write_text(DumpJson(Status), encoding="utf-8")
        _ = Response.write_text(DumpJson(Output), encoding="utf-8")
    return (*Options, str(TmpPath / "Case03"))
