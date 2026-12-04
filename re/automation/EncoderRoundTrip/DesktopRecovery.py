import hashlib
import json
from pathlib import Path, PureWindowsPath
import subprocess

from ApplicationWorkers.ApplicationProtocol import write_new
from EncoderRoundTrip.DesktopAttemptLedger import DesktopAttemptLedger
from EncoderRoundTrip.Pipeline import ROLES
from NativeAcceptance.DesktopProcessIdentity import OwnedDesktopProcesses
from NativeAcceptance.Records import FileHash, ReadBytes, ReadJson
from NativeAcceptance.VerifyBatch import DesktopIdentity, DesktopRetryCandidate, HealthyControl, ReadControl, SameValues


PLAN_NAME = "DesktopRecoveryPlan.json"
LEDGER_NAME = "DesktopAttemptLedger.json"
REPORT_NAME = "NativeVerification.json"
ROLE_ORDER = ("native", "native_edit", *ROLES)


def digest_json(record):
    return hashlib.sha256(json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def evidence_path(base, relative):
    path = PureWindowsPath(relative)
    if path.anchor or ".." in path.parts or not path.parts:
        raise ValueError("invalid desktop recovery evidence path")
    candidate = base.joinpath(*path.parts)
    if candidate.resolve(strict=True) != candidate:
        raise ValueError("desktop recovery evidence must stay within its original campaign")
    return candidate


def read_pinned(path, expected_sha256):
    data = ReadBytes(path, 16 * 1024 * 1024)
    if hashlib.sha256(data).hexdigest() != expected_sha256:
        raise ValueError(f"desktop recovery evidence digest differs: {path.name}")
    return json.loads(data)


def source_inventory(root):
    paths = {
        path for path in (root / "src").rglob("*")
        if path.suffix in (".py", ".json", ".xz") and path.is_file()
    }
    paths.update(
        path for directory in ("re/automation/EncoderRoundTrip", "re/automation/NativeAcceptance", "re/tooling/sw2026")
        for path in (root / directory).rglob("*.py")
    )
    return digest_json({path.relative_to(root).as_posix(): FileHash(path) for path in paths})


def begin_recovery_wave(root, campaign, wave, trials, template):
    corpus = ReadJson(campaign / "Corpus.json")
    (asset,) = corpus["assets"]
    plan = [{"trial": trial["trial"], "depth_mm": trial["depth_mm"]} for trial in trials]
    binding = {
        "source_revision": corpus["source_revision"],
        "source_inventory_sha256": source_inventory(root),
        "plan_sha256": digest_json(plan),
        "corpus_sha256": FileHash(campaign / "Corpus.json"),
        "source_sha256": asset["sha256"],
        "format": "solidworks.sldprt",
        "configuration": None,
        "template_sha256": FileHash(template),
        "control_sha256": hashlib.sha256(ReadControl(root, "solidworks")).hexdigest(),
        "wave": wave.name,
    }
    encoded = json.dumps({"schema": 1, "binding": binding, "trials": plan}, sort_keys=True, allow_nan=False).encode()
    write_new(wave / PLAN_NAME, encoded + b"\n")
    return DesktopAttemptLedger(wave / LEDGER_NAME, campaign_directory=campaign, binding=binding, create=True)


def seal_recovery_wave(campaign, wave, outcomes):
    receipts = {}
    for row in outcomes:
        if row["status"] == "passed":
            directory = campaign / f"Trial{row['trial']:03}"
            receipts[str(row["trial"])] = {
                relative: FileHash(directory / relative)
                for role in ROLES
                for relative in (f"Writer/{role}-receipt.json", f"{role}-attachment.json")
            }
    return {
        "wave": wave.name,
        "plan_sha256": FileHash(wave / PLAN_NAME),
        "ledger_sha256": FileHash(wave / LEDGER_NAME),
        "report_sha256": FileHash(wave / REPORT_NAME),
        "published_receipts": receipts,
    }


def control_build(wave, report, binding, authenticated):
    controls = {
        phase: read_pinned(evidence_path(wave, reference["path"]), reference["sha256"])
        for phase, reference in report["controls"].items()
    }
    before, after = controls["before"], controls["after"]
    measured = [
        result for row, _, result in authenticated
        if row["phase"] in ("control-before", "control-after") and row["status"] == "success"
    ]
    before_life = DesktopIdentity(before, binding["control_sha256"], None, ("measure",))
    after_life = DesktopIdentity(after, binding["control_sha256"], None, ("measure",))
    if (
        measured != [before, after]
        or not all(HealthyControl(control) for control in (before, after))
        or not SameValues(before["rebuilt"], after["rebuilt"]) or before["build"] != after["build"]
        or before["pid"] == after["pid"] or before["nonce"] == after["nonce"]
        or after_life["started"] < before_life["ended"]
    ):
        raise ValueError("desktop recovery requires healthy stock controls on the same SolidWorks build")
    processes = OwnedDesktopProcesses()
    processes.register("control-before", "stock", before)
    processes.register("control-after", "stock", after)
    for row, _, result in authenticated:
        if row["phase"] in ("editor", "reopen"):
            lifetime = row["lifetime"]
            if lifetime["started"] < before_life["ended"] or after_life["started"] < lifetime["ended"]:
                raise ValueError("desktop recovery native attempt lies outside its stock controls")
            if row["status"] == "success":
                if row["build"] != before["build"] or result["pid"] in (before["pid"], after["pid"]):
                    raise ValueError("desktop recovery group used a different build or a stock control PID")
                processes.register(row["phase"], row["session"], result)
    return before["build"]


def plan_desktop_recovery(root, campaign, source, template, expected_batch_sha256):
    try:
        return read_recovery_plan(root, campaign, source, template, expected_batch_sha256)
    except (AttributeError, IndexError, KeyError, TypeError) as error:
        raise ValueError("the original campaign lacks complete desktop recovery evidence") from error


def read_recovery_plan(root, campaign, source, template, expected_batch_sha256):
    root = Path(root).resolve(strict=True)
    campaign = Path(campaign).resolve(strict=True)
    source = Path(source).resolve(strict=True)
    template = Path(template).resolve(strict=True)
    summary = read_pinned(campaign / "BatchResult.json", expected_batch_sha256)
    if summary["status"] != "failed" or summary.get("error"):
        raise ValueError("desktop recovery requires a closed partial campaign")
    if sorted(row["trial"] for row in summary["trials"]) != list(range(1, summary["requested_trials"] + 1)):
        raise ValueError("desktop recovery trial ID is ambiguous")
    corpus = ReadJson(campaign / "Corpus.json")
    (asset,) = corpus["assets"]
    revision = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    if (
        revision != corpus["source_revision"] or (root / asset["path"]).resolve(strict=True) != source
        or FileHash(source) != asset["sha256"]
    ):
        raise ValueError("desktop recovery source bytes and revision must match the original campaign")
    scope = {
        "source_revision": revision,
        "source_inventory_sha256": source_inventory(root),
        "corpus_sha256": FileHash(campaign / "Corpus.json"),
        "source_sha256": asset["sha256"], "template_sha256": FileHash(template),
        "format": "solidworks.sldprt", "configuration": None,
        "control_sha256": hashlib.sha256(ReadControl(root, "solidworks")).hexdigest(),
    }
    candidates = []
    preserved = []
    excluded = []
    builds = set()
    for wave_summary in summary["waves"]:
        sealed = wave_summary["recovery"]
        wave = evidence_path(campaign, sealed["wave"])
        plan = read_pinned(wave / PLAN_NAME, sealed["plan_sha256"])
        binding = plan["binding"]
        trials = plan["trials"]
        if (
            plan["schema"] != 1 or any(binding[k] != value for k, value in scope.items())
            or binding["plan_sha256"] != digest_json(trials) or binding["wave"] != wave.name
        ):
            raise ValueError("desktop recovery wave plan does not bind this campaign and its sources")
        report = read_pinned(wave / REPORT_NAME, sealed["report_sha256"])
        if (
            report.get("error") or not report.get("controls_healthy") or not report.get("sources_unchanged")
            or report["source_revision"] != revision or report["application"] != "solidworks"
            or len(report["cases"]) != len(trials) * len(ROLE_ORDER)
        ):
            raise ValueError("desktop recovery requires a healthy, fully accounted verification report")
        ledger = DesktopAttemptLedger(
            wave / LEDGER_NAME, campaign_directory=campaign, binding=binding,
            expected_sha256=sealed["ledger_sha256"],
        )
        authenticated = [(row, *ledger.read(row["nonce"])) for row in ledger.records()]
        builds.add(control_build(wave, report, binding, authenticated))
        wave_candidates, wave_preserved, wave_excluded = recover_wave(
            campaign, wave, trials, report, summary["trials"], sealed, authenticated,
        )
        candidates.extend(wave_candidates)
        preserved.extend(wave_preserved)
        excluded.extend(wave_excluded)
    if sorted([item["trial"] for item in candidates] + preserved + excluded) != list(range(1, summary["requested_trials"] + 1)):
        raise ValueError("desktop recovery wave plans do not cover the original campaign")
    if len(builds) != 1 or not candidates:
        raise ValueError("desktop recovery requires one original build and at least one proven transient trial")
    return {
        "schema": 1, "original_batch_sha256": expected_batch_sha256,
        "original_application_build": builds.pop(), **scope,
        "retry_trials": sorted(candidates, key=lambda trial: trial["trial"]),
        "preserved_trials": sorted(preserved), "excluded_trials": sorted(excluded),
    }


def recover_wave(campaign, wave, trials, report, outcomes, sealed, authenticated):
    sessions = {row["session"]: row for row, _, _ in authenticated}
    if len(sessions) != len(authenticated):
        raise ValueError("desktop recovery session is ambiguous")
    reported = [row for row in outcomes if row["batch"] == wave.name]
    rows = {row["trial"]: row for row in reported}
    if len(reported) != len(rows) or sorted(rows) != sorted(trial["trial"] for trial in trials):
        raise ValueError("desktop recovery trial ID is ambiguous")
    candidates, preserved, excluded = [], [], []
    for offset, trial in enumerate(trials):
        number = trial["trial"]
        if rows[number]["depth_mm"] != trial["depth_mm"]:
            raise ValueError("desktop recovery trial depth differs")
        indexes = [offset + role_index * len(trials) for role_index in range(len(ROLE_ORDER))]
        candidates_in_trial = []
        all_reported = True
        for index in indexes:
            case = report["cases"][index]
            reference = case.get("evidence")
            if reference is None or case.get("status") != "passed" and not case.get("retry_candidate"):
                all_reported = False
                continue
            expected_detail = f"{report['evidence_directory']}/case-{index}-detail.json"
            if reference["path"] != expected_detail:
                raise ValueError("desktop recovery case detail is outside its original case")
            detail = read_pinned(evidence_path(wave, reference["path"]), reference["sha256"])
            if any(detail[key] != case[key] for key in ("path", "source_sha256", "status", "measurement_status", "full_semantics_verified")):
                raise ValueError("desktop recovery case detail contradicts its report")
            if case["status"] == "passed" and case["measurement_status"] == "passed" and case["full_semantics_verified"]:
                continue
            if not case.get("retry_candidate") or not DesktopRetryCandidate(detail):
                all_reported = False
                continue
            for rejection in detail["rejections"]:
                retryable_session(sessions, index, case, rejection)
            candidates_in_trial.append(index)

        status = rows[number]["status"]
        hashes = sealed["published_receipts"].get(str(number))
        if status == "passed":
            directory = evidence_path(campaign, f"Trial{number:03}")
            names = {path for role in ROLES for path in (f"Writer/{role}-receipt.json", f"{role}-attachment.json")}
            if (
                not all_reported or candidates_in_trial or not isinstance(hashes, dict) or set(hashes) != names
                or any(FileHash(evidence_path(directory, path)) != digest for path, digest in hashes.items())
            ):
                raise ValueError("published desktop receipts do not bind the successful trial")
            preserved.append(number)
        elif hashes is not None:
            raise ValueError("unsuccessful desktop trial has sealed receipts")
        elif all_reported and candidates_in_trial:
            candidates.append({**trial, "retryable_case_indexes": candidates_in_trial})
        else:
            excluded.append(number)
    return candidates, preserved, excluded


def retryable_session(sessions, index, case, rejection):
    details = rejection["details"]
    row = sessions[details["session_directory"]]
    request = row["request"]
    operation = request["operation"]
    stage = rejection["stage"]
    if stage == "editor":
        name = f"Part{index:04}Source.SLDPRT"
        digest = case["source_sha256"]
        allowed = operation == "edit" or (operation == "measure" and request.get("cohort_case_index") == index)
        if operation == "measure":
            name = "source.SLDPRT"
    else:
        name = f"Part{index:04}Edit{rejection['edit_index']:02}.SLDPRT"
        digest = rejection["saved_sha256"]
        allowed = operation == "reopen"
    planned = request.get("items", [request])
    lifetime = row["lifetime"]
    if (
        not allowed or row["phase"] != stage or row["status"] != "retryable"
        or not any(
            item["source"] == name and item["source_sha256"] == digest and item.get("configuration") is None
            for item in planned
        )
        or any(lifetime[key] != value for key, value in details["native_failure"].items())
    ):
        raise ValueError("desktop recovery case is not bound to the recorded transient group")
