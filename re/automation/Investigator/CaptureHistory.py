import re
from pathlib import Path

from Investigator.Storage import digest, read
from Records import digest as record_digest


HANDLE = re.compile(r"capture-[0-9a-f]{16}")
PIN = re.compile(r"[0-9a-f]{64}")


def claims_in(value):
    if isinstance(value, dict):
        handle, pin = value.get("capture_id"), value.get("capture_receipt")
        if isinstance(handle, str) and HANDLE.fullmatch(handle):
            controls = None
            keys = ("feature", "quantity", "values", "mode")
            if all(key in value for key in keys) and isinstance(value["values"], list):
                proposed = [value[key] for key in keys]
                if "capture-" + digest(proposed)[:16] == handle:
                    controls = proposed
            yield handle, pin if isinstance(pin, str) and PIN.fullmatch(pin) else None, controls
        for child in value.values():
            yield from claims_in(child)
    elif isinstance(value, list):
        for child in value:
            yield from claims_in(child)


def recover_owned(configuration, handle, pin):
    from CatalogueReplay import capture_inputs, choose_cases

    if configuration is None:
        return None
    try:
        owner = Path(configuration["directory"]).resolve(strict=True)
        folder = owner / "Native" / handle.removeprefix("capture-")
        output = folder / "Capture"
        state = read(folder / "State.json")
        controls = [state[key] for key in ("feature", "quantity", "values", "mode")]
        if (state["handle"] != handle or "capture-" + digest(controls)[:16] != handle
            or Path(state["output"]).resolve(strict=True) != output or output.resolve(strict=True) != output):
            return None
        result = output / "CatalogueResult.json"
        if digest(result.read_bytes()) != pin:
            return None
        report, plan = read(result), read(output / "AuthoringPlan.json")
        if (plan["source_revision"] != configuration["native_revision"] or plan["mode"] != state["mode"]
            or report["plan_sha256"] != plan["inputs_sha256"]
            or report["plan_sha256"] != record_digest([plan["source_revision"], plan["mode"], plan["samples"]])):
            return None
        identities = {identity for identity, entry in report["samples"].items() if entry["native_verified"] is True}
        for case in choose_cases(report, sorted(identities)) if identities else ():
            row = plan["samples"][case[0]]
            definition = {key: value for key, value in row["case"].items() if key != "id"}
            if (case[0] != "solidworks:" + record_digest(definition)[:16]
                or row["feature"] != state["feature"]
                or definition["parameters"][state["quantity"]] not in state["values"]):
                return None
            capture_inputs(case, output / "Store")
        if digest(result.read_bytes()) != pin:
            return None
        return report
    except (OSError, ValueError, TypeError, KeyError):
        return None
