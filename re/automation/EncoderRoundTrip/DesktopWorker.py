import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "re/automation"), str(ROOT / "re/tooling/sw2026")]

from EncoderRoundTrip.DesktopAuthorLock import DesktopEditSaveFailure
from NativeAcceptance.Records import FileHash, ReadJson, WriteJson
from NativeAcceptance.SolidWorksCom import Member
from NativeAcceptance.SolidWorksMeasure import MeasureSource, NativeCleanReopenFailure, NativeDesktopReopenFailure, NativeSharingViolation
from ObserveEncoderRoundTrip import NativeAuthorInfrastructure, author


RETRYABLE_COM_ERRORS = {
    -2147417851,  # RPC_E_SERVERFAULT
    -2147417848,  # RPC_E_DISCONNECTED
    -2147023174,  # RPC_S_SERVER_UNAVAILABLE
    -2147023170,  # RPC_S_CALL_FAILED
}


class NativeRegistrationTimeout(TimeoutError):
    def __init__(self, pid):
        self.pid = pid
        super().__init__("owned process did not register its PID-specific COM object")


def attach(pid):
    import pythoncom
    from win32com.client import Dispatch

    expected = f"solidworks_pid_{pid}"
    ctx = pythoncom.CreateBindCtx(0)
    until = time.monotonic() + 60
    while time.monotonic() < until:
        table = pythoncom.GetRunningObjectTable()
        for moniker in table.EnumRunning():
            try:
                name = moniker.GetDisplayName(ctx, None).lower().lstrip("!")
            except pythoncom.com_error:
                continue
            if name == expected:
                obj = table.GetObject(moniker)
                app = Dispatch(obj.QueryInterface(pythoncom.IID_IDispatch))
                if int(Member(app, "GetProcessID")) != pid or Member(app, "GetDocumentCount"):
                    raise ValueError("owned process identity or initial document count differs")
                return app
        time.sleep(0.15)
    raise NativeRegistrationTimeout(pid)


def main(folder, pid):
    request = ReadJson(folder / "Request.json")
    app = attach(pid)
    WriteJson(folder / "Attached.json", {"pid": pid, "nonce": request["nonce"]})
    app.UserControlBackground = True
    app.Visible = False
    if request["operation"] == "standby":
        WriteJson(folder / "Ready.json", {"pid": pid, "nonce": request["nonce"], "documents": 0})
        sys.stdin.buffer.read(1)
        result = {"status": "standby_released"}
    elif request["operation"] == "author":
        rows = []
        for item in request["items"]:
            name = item["name"]
            if Path(name).name != name or not name.endswith(".SLDPRT"):
                raise ValueError("invalid native control name")
            rows.append(
                author(
                    app,
                    Path(request["template"]),
                    folder / name,
                    item["points"],
                    item["depth_m"],
                    retain_document=True,
                    desktop_author=True,
                    save_campaign=request["desktop_save_campaign"],
                )
            )
        result = {"observations": rows}
    elif request["operation"] == "measure":
        campaign = request["desktop_save_campaign"] if request["role"] == "candidate" else None
        result = MeasureSource(app, folder, request, retain_document=True, save_campaign=campaign)
    elif request["operation"] in ("edit", "reopen"):
        role = "candidate" if request["operation"] == "edit" else "control"
        rows = []
        names = set()
        campaign = request["desktop_save_campaign"] if role == "candidate" else None
        for item in request["items"]:
            name = Path(item["source"])
            if (
                name.name != item["source"] or not name.stem.isascii() or not name.stem.isalnum()
                or name.suffix != ".SLDPRT" or name.name.lower() in names
                or item["role"] != role
                or FileHash(folder / name) != item["source_sha256"]
            ):
                raise ValueError("invalid native group source identity")
            names.add(name.name.lower())
            record = MeasureSource(
                app, folder, item, retain_document=True, edit_prefix=f"{name.stem}-edit-",
                save_campaign=campaign, fresh_reopen=request["operation"] == "reopen",
            )
            rows.append({
                **record, "group_source": name.name, "source_sha256": item["source_sha256"],
                "requested_configuration": item.get("configuration"),
            })
        result = {"observations": rows}
    else:
        raise ValueError("unknown batch operation")
    count = int(Member(app, "GetDocumentCount"))
    expected = 0 if request["operation"] == "standby" else len(request.get("items", [request]))
    if count != expected:
        raise ValueError("retained document count differs from the batch")
    WriteJson(
        folder / "Worker.json", {**result, "pid": pid, "nonce": request["nonce"], "documents_at_stop": count}
    )


if __name__ == "__main__":
    try:
        main(Path(sys.argv[1]), int(sys.argv[2]))
    except Exception as error:
        failure = {
            "error": str(error),
            "type": type(error).__name__,
            "retryable": isinstance(error, (TimeoutError, NativeSharingViolation, NativeAuthorInfrastructure))
            or getattr(error, "hresult", None) in RETRYABLE_COM_ERRORS,
        }
        if isinstance(error, NativeSharingViolation):
            failure.update(
                sharing_violation=True,
                source=error.source,
                load_errors=error.load_errors,
                load_warnings=error.load_warnings,
            )
        if isinstance(error, NativeAuthorInfrastructure):
            failure.update(
                author_infrastructure=True,
                author_operation=error.operation,
                author_destination=error.destination,
                save_status=error.save_status,
            )
        if isinstance(error, NativeDesktopReopenFailure):
            clean_reopen = isinstance(error, NativeCleanReopenFailure)
            failure.update(clean_reopen_failure=clean_reopen, retryable=clean_reopen, **error.request)
        if isinstance(error, NativeRegistrationTimeout):
            failure.update(registration_timeout=True, owned_pid=error.pid)
        if isinstance(error, DesktopEditSaveFailure):
            failure.update(
                edit_save_failure=True, destination=error.destination, save_status=error.save_status,
                hresult=error.hresult, retryable=error.retryable or (
                    error.save_status["errors"] == error.save_status["warnings"] == 0
                    and error.hresult in RETRYABLE_COM_ERRORS
                ),
            )
        if hasattr(error, "restore_failure"):
            failure["restore_failure"] = error.restore_failure
        WriteJson(Path(sys.argv[1]) / "Failure.json", failure)
        raise
