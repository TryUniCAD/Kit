from contextlib import contextmanager
import time

from ApplicationWorkers.SolidWorksAvailability import HoldMutex
from NativeAcceptance.Records import WriteJson


AUTHOR_SAVE_TIMEOUT_MS = 45_000


class AuthorSaveTimeout(TimeoutError):
    def __init__(self, wait_seconds):
        super().__init__("SOLIDWORKS desktop save mutex deadline was exceeded")
        self.wait_seconds = wait_seconds


@contextmanager
def author_save_lock(campaign_token):
    if len(campaign_token) != 48 or any(ch not in "0123456789abcdef" for ch in campaign_token):
        raise ValueError("invalid desktop author save campaign identity")
    started = time.monotonic()
    with HoldMutex(r"Local\KitDesktopAuthorSave-" + campaign_token, AUTHOR_SAVE_TIMEOUT_MS) as held:
        waited = time.monotonic() - started
        if not held:
            raise AuthorSaveTimeout(waited)
        yield waited

class DesktopEditSaveFailure(ValueError):
    def __init__(self, path, status, *, retryable=False, cause=None):
        super().__init__(f"SOLIDWORKS desktop edit save failed for {path.name}: {status}")
        self.destination = path.name
        self.save_status = status
        self.retryable = retryable
        self.hresult = getattr(cause, "hresult", None)


def save_desktop_edit(document, path, campaign_token):
    import pythoncom
    from win32com.client import VARIANT

    errors = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warnings = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    export = VARIANT(pythoncom.VT_DISPATCH, None)
    status = {
        "saved": None, "errors": None, "warnings": None,
        "save_mutex_wait_seconds": None, "save_call_seconds": None,
    }
    call_error = None
    try:
        with author_save_lock(campaign_token) as waited:
            if path.exists():
                raise ValueError("desktop edit save destination already exists")
            status["save_mutex_wait_seconds"] = waited
            started = time.monotonic()
            try:
                status["saved"] = bool(document.Extension.SaveAs(str(path), 0, 1, export, errors, warnings))
            except Exception as error:
                call_error = error
            finally:
                status.update(
                    save_call_seconds=time.monotonic() - started,
                    errors=int(errors.value), warnings=int(warnings.value),
                )
    except AuthorSaveTimeout as error:
        status["save_mutex_wait_seconds"] = error.wait_seconds
        status["error"] = str(error)
        WriteJson(path.with_suffix(".Save.json"), status)
        raise DesktopEditSaveFailure(path, status, retryable=True, cause=error) from error

    status["destination_present"] = path.is_file()
    if call_error is not None:
        status["error"] = f"{type(call_error).__name__}: {call_error}"
    WriteJson(path.with_suffix(".Save.json"), status)
    if call_error is not None:
        raise DesktopEditSaveFailure(path, status, cause=call_error) from call_error
    if not (status["saved"] and status["errors"] == status["warnings"] == 0 and status["destination_present"]):
        transient = not status["saved"] and status["errors"] == 1 and status["warnings"] == 0
        raise DesktopEditSaveFailure(path, status, retryable=transient)
    return status
