import os
import platform
import re
from pathlib import Path

from Investigator.Actions import validate
from Investigator.Privacy import check_public
from Investigator.Storage import read


class RuntimeNotReady(ValueError):
    def __init__(self, component):
        self.component = component
        super().__init__(component)


def inspect_runtime(spec):
    facts = {"python": platform.python_version(), "numerical_inference": "unavailable", "windows_native": "not_required"}
    try:
        from InferenceSearch import search_fields
        import numpy

        if not callable(search_fields):
            raise ImportError("numerical search entrypoint unavailable")
        facts.update(numerical_inference="available", numpy=numpy.__version__)
    except ImportError:
        if spec["catalogues"]:
            raise RuntimeNotReady("numerical_inference")
    if spec["host"] is not None and os.name == "nt":
        try:
            import win32api
            import win32con
            import win32event
            import win32job
            import win32process
        except ImportError:
            raise RuntimeNotReady("windows_native_supervision")
        facts["windows_native"] = "available"
    return check_public(facts)


def prior_history(shared, scopes):
    rows = []
    for scope in scopes[-8:]:
        if not isinstance(scope, str) or not re.fullmatch("[0-9a-f]{64}", scope):
            raise ValueError("historical decision scope is invalid")
        folder = Path(shared) / "Investigator" / scope
        for entry in sorted(folder.glob("Decision*")):
            if not (entry / "Response.json").is_file() or not (entry / "ToolResult.json").is_file():
                continue
            response = validate(read(entry / "Response.json", 1024 * 1024))
            result = check_public(read(entry / "ToolResult.json"))
            rows.append(check_public({"historical_scope": scope, "action": response["action"], "result": result}))
            rows = rows[-12:]
    return rows
