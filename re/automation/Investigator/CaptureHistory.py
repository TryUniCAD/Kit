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


def owned_state(configuration, handle):
    if configuration is None or not HANDLE.fullmatch(handle):
        raise ValueError("the historical capture scope is unavailable")
    owner = Path(configuration["directory"]).resolve(strict=True)
    folder = owner / "Native" / handle.removeprefix("capture-")
    output = folder / "Capture"
    state = read(folder / "State.json")
    controls = [state[key] for key in ("feature", "quantity", "values", "mode")]
    if (folder.resolve(strict=True) != folder or state["handle"] != handle
        or "capture-" + digest(controls)[:16] != handle or Path(state["output"]) != output):
        raise ValueError("the historical capture state does not bind the requested handle")
    return output, controls


def owned_controls(configuration, handle):
    try:
        return owned_state(configuration, handle)[1]
    except (OSError, ValueError, TypeError, KeyError):
        return None


def ordered_selections(plan, controls):
    feature, quantity, values, _ = controls
    by_value = {}
    if plan.get("parameter_grid", "baseline") != "baseline":
        raise ValueError("owned capture must use the baseline authoring grid")
    for identity, selection in plan["samples"].items():
        case = selection["case"]
        definition = {key: value for key, value in case.items() if key != "id"}
        case_id = record_digest(definition)[:16]
        value = definition["parameters"][quantity]
        if (identity != "solidworks:" + case_id or case["id"] != case_id
            or selection["application"] != "solidworks" or selection["feature"] != feature or value in by_value):
            raise ValueError("owned capture plan differs from its targeted controls")
        by_value[value] = selection
    if len(by_value) != len(values) or set(by_value) != set(values):
        raise ValueError("owned capture plan changed the targeted control roster")
    return [by_value[value] for value in values]


def recover_owned(configuration, handle, pin):
    from CatalogueReplay import capture_inputs, choose_cases

    try:
        output, controls = owned_state(configuration, handle)
        if output.resolve(strict=True) != output:
            return None
        result = output / "CatalogueResult.json"
        if digest(result.read_bytes()) != pin:
            return None
        report, plan = read(result), read(output / "AuthoringPlan.json")
        selected = ordered_selections(plan, controls)
        if (plan["source_revision"] != configuration["native_revision"] or plan["mode"] != controls[-1]
            or report["plan_sha256"] != plan["inputs_sha256"]
            or report["plan_sha256"] != record_digest([plan["source_revision"], plan["mode"], selected])):
            return None
        identities = {identity for identity, entry in report["samples"].items() if entry["native_verified"] is True}
        for case in choose_cases(report, sorted(identities)) if identities else ():
            if case[0] not in plan["samples"]:
                return None
            capture_inputs(case, output / "Store")
        if digest(result.read_bytes()) != pin:
            return None
        return report
    except (OSError, ValueError, TypeError, KeyError):
        return None
