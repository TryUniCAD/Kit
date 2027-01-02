from hashlib import sha256
import json

from NativeAcceptance.CompareDocument import SameValues
from NativeAcceptance.Records import FileHash, ReadBytes
from NativeAcceptance.VerifyBatch import CheckMeasurement, DesktopLoadClean


def UniqueFields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate field in part evidence")
    return fields


def WindowsTicks(value):
    if not isinstance(value, str) or not value.startswith("windows:"):
        raise ValueError("missing SOLIDWORKS process time")
    ticks = value[8:]
    if not 1 <= len(ticks) <= 20 or not ticks.isascii() or not ticks.isdecimal() or ticks.startswith("0") or int(ticks) >= 1 << 64:
        raise ValueError("invalid SOLIDWORKS process time")
    return int(ticks)


def CleanSave(status):
    return (
        type(status) is list and len(status) == 3 and status[0] is True
        and all(type(value) is int and value == 0 for value in status[1:])
    )


def RetainedSession(work, role, source_hash, live=None):
    if FileHash(work / "source.SLDPRT") != source_hash:
        raise ValueError("retained part differs from the requested source")
    records, hashes = {}, {}
    for name in ("request", "response"):
        data = ReadBytes(work / f"{name}.json", 16 * 1024 * 1024)
        records[name] = json.loads(data, object_pairs_hook=UniqueFields)
        hashes[name + "_sha256"] = sha256(data).hexdigest()
    request, response = records["request"], records["response"]
    if (
        request["source"] != "source.SLDPRT" or request["role"] != role
        or request["source_sha256"] != source_hash or response["source_sha256"] != source_hash
        or not isinstance(request["nonce"], str) or not request["nonce"] or request["nonce"] != response["nonce"]
        or request["configuration"] is not None
    ):
        raise ValueError("retained request and measurement disagree")
    if live is not None and (request.get("part_evidence") is not True or response != live):
        raise ValueError("retained response changed during measurement")
    if "observations_truncated" in response or "secondary_failures" in response or "error" in response:
        raise ValueError(response.get("error", "part session contains incomplete observations"))
    if not CheckMeasurement(response) or not DesktopLoadClean(response):
        raise ValueError(response.get("error", "open, rebuild or feature health failed"))
    if response["application"] != "solidworks" or type(response["pid"]) is not int or not 1 <= response["pid"] <= 0xFFFFFFFF:
        raise ValueError("missing SOLIDWORKS process identity")
    if role == "control" and response["edits"] != []:
        raise ValueError("a control or reopened part was edited")
    if "part_evidence" in request and request["part_evidence"] is not True:
        raise ValueError("invalid part evidence request")
    if ("process_start" in response) != (request.get("part_evidence") is True):
        raise ValueError("inconsistent SOLIDWORKS process evidence")
    if request.get("part_evidence"):
        if WindowsTicks(response["process_start"]) >= WindowsTicks(response.get("process_end")):
            raise ValueError("invalid SOLIDWORKS process lifetime")
        if type(response.get("exit_code")) is not int or response["exit_code"] != 0:
            raise ValueError("missing or unclean SOLIDWORKS process exit")
        if response.get("exit_observed") is not True or any("restore_failure" in edit for edit in response["edits"]):
            raise ValueError("incomplete SOLIDWORKS process lifetime")
    elif {"exit_observed", "exit_code", "process_end"}.intersection(response) or any(
        "save_status" in edit or "saved_sha256" in edit for edit in response["edits"]
    ):
        raise ValueError("partial SOLIDWORKS process evidence")
    return response, hashes


def SavedPart(work, editor, index):
    if not 0 <= index < len(editor["edits"]) <= 16:
        raise ValueError("no matching saved edit")
    edit = editor["edits"][index]
    name = f"edit-{index}.SLDPRT"
    if edit["saved"] != name or not SameValues(edit["restored"], editor["rebuilt"]):
        raise ValueError("saved edit name or restored state differs")
    if "process_start" in editor:
        status = json.loads(ReadBytes(work / f"save-{index}.json", 16 * 1024 * 1024), object_pairs_hook=UniqueFields)
        if (
            not isinstance(status, dict) or set(status) != {"nonce", "parameter", "saved", "save_status"}
            or status["nonce"] != editor["nonce"] or status["parameter"] != edit["parameter"]
            or status["saved"] != name or not CleanSave(status["save_status"]) or not CleanSave(edit.get("save_status"))
        ):
            raise ValueError("unclean or mismatched SOLIDWORKS save")
    payload = ReadBytes(work / name)
    if not payload:
        raise ValueError("empty saved edit")
    if "process_start" in editor and sha256(payload).hexdigest() != edit["saved_sha256"]:
        raise ValueError("saved edit changed after the editor exited")
    return payload


def CompareReopen(editor, index, reopened):
    if (
        editor["build"] != reopened["build"] or editor["pid"] == reopened["pid"]
        or editor["nonce"] == reopened["nonce"] or ("process_start" in editor) != ("process_start" in reopened)
    ):
        raise ValueError("saved edit needs a fresh process on the same build")
    if "process_start" in editor:
        if WindowsTicks(editor["process_end"]) >= WindowsTicks(reopened["process_start"]):
            raise ValueError("saved edit needs a later SOLIDWORKS process")
    if not SameValues(reopened["rebuilt"], editor["edits"][index]["measured"]):
        raise ValueError("saved edit differs after a fresh reopen")


def InspectPair(candidate, reopen, index, source_hash, edit_hash):
    editor, first = RetainedSession(candidate, "candidate", source_hash)
    if sha256(SavedPart(candidate, editor, index)).hexdigest() != edit_hash:
        raise ValueError("saved edit digest differs")
    verifier, second = RetainedSession(reopen, "control", edit_hash)
    CompareReopen(editor, index, verifier)
    return {
        "schema": "kit.sw2026.retained-edit-comparison.v1", "build": editor["build"],
        "source_sha256": source_hash, "edit_sha256": edit_hash, "parameter": editor["edits"][index]["parameter"],
        "editor": first, "reopen": second, "comparison": "matched",
    }
