import argparse
import hashlib
import json
import math
import re
import stat
import time
from pathlib import Path


# Anchor executable pins to the supervisor and exporter source layout.
AUTHORING = Path("re/automation/InferenceGrid/Authoring")
# Match workers even when their parent has already exited.
WORKERS = ("SuperviseResearch.py", "GapModelRepair.py", "GapRepairLink.py",
           "GapProgress.py", "GapIntake.py", "RepairDispatch.py")
# Preserve the dispatcher's terminal ticket states.
FINAL = {"repair_exhausted", "repair_proposed_replay_needed"}
# Bound memory while reading operator-supplied records.
MAX_JSON = 8 * 1024 * 1024


# Reject conflicting JSON keys before evidence is interpreted.
def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


# Refuse nonstandard numeric values in evidence.
def invalid_constant(value):
    raise ValueError(f"invalid JSON number {value}")


# Reject paths that would otherwise resolve against the caller's directory.
def absolute(value):
    if not isinstance(value, str) or not Path(value).is_absolute():
        raise ValueError("absolute path required")
    return Path(value)


# Match the supervisor's canonical settings digest.
def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()


# Keep full revision and content pins distinct from abbreviated identifiers.
def hex_pin(value, size=64):
    return isinstance(value, str) and re.fullmatch(f"[0-9a-f]{{{size}}}", value) is not None


# Require actual timestamps and reject booleans and non-finite numbers.
def timestamp(value):
    return type(value) in (int, float) and math.isfinite(value) and value > 0


# Walk only structured process argv and identify rollout paths case-insensitively.
def normalized(value):
    return str(value).replace("\\", "/").casefold()


# Accumulate independent evidence failures and detect changes during inspection.
class Evidence:
    # Bound report size independently of the number of input rows.
    def __init__(self):
        self.blockers = []
        self.count = 0
        self.stamps = {}

    # Preserve total failures when a large input exceeds the display cap.
    def block(self, code, source, detail):
        self.count += 1
        if len(self.blockers) < 200:
            self.blockers.append(dict(code=code, source=str(source), detail=str(detail)))

    # Record missing paths too so late publications invalidate the check.
    def stamp(self, path):
        try:
            info = path.stat()
        except FileNotFoundError:
            signature = None
        else:
            signature = (info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns, info.st_mode)
        if path not in self.stamps and len(self.stamps) >= 30000:
            raise ValueError("evidence path limit exceeded")
        self.stamps.setdefault(path, signature)
        return signature

    # Read each JSON record under a fixed byte limit and retain its exact digest.
    def read(self, path, kind=dict, optional=False):
        signature = self.stamp(path)
        if signature is None and optional:
            return kind(), None
        if signature is None or not stat.S_ISREG(signature[-1]) or signature[1] > MAX_JSON:
            raise ValueError(f"missing, irregular or oversized JSON at {path}")
        with path.open("rb") as stream:
            raw = stream.read(MAX_JSON + 1)
        if len(raw) > MAX_JSON:
            raise ValueError(f"oversized JSON at {path}")
        value = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique, parse_constant=invalid_constant)
        if not isinstance(value, kind):
            raise ValueError(f"expected {kind.__name__} at {path}")
        return value, hashlib.sha256(raw).hexdigest()

    # Stream executable files so validation uses constant memory per pin.
    def check_pin(self, path, expected, actual=None):
        if not hex_pin(expected):
            self.block("missing_pin", path, "valid SHA-256 required")
            return
        if actual is None:
            signature = self.stamp(path)
            if signature is None or not stat.S_ISREG(signature[-1]):
                self.block("missing_pin", path, "pinned regular file is missing")
                return
            with path.open("rb") as stream:
                actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual != expected:
            self.block("pin_mismatch", path, "SHA-256 differs")

    # Keep one inaccessible component from masking the remaining checks.
    def inspect(self, source, check, *args):
        try:
            return check(self, *args)
        except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError, RecursionError, OverflowError) as error:
            self.block("unknown", source, error)
            return None

    # Treat a changing or unreadable source as insufficient evidence.
    def finish(self):
        for path, before in self.stamps.items():
            try:
                after = self.stamp(path)
                if after != before:
                    self.block("unknown", path, "evidence changed during the scan")
            except OSError as error:
                self.block("unknown", path, error)
        return dict(status="blocked" if self.count else "clear", blocker_count=self.count,
                    blockers=self.blockers, evidence_paths=len(self.stamps))


# Validate one side of the rollout pair and discover its operational paths.
def configuration(e, path, guard, output, store, guard_hash):
    cfg, raw_hash = e.read(path)
    if not hex_pin(cfg.get("revision"), 40):
        e.block("missing_pin", path, "supervisor revision must be a full commit ID")
    e.check_pin(guard / "Status.json", cfg.get("snapshot"), guard_hash)
    if absolute(cfg["output"]).resolve() != output:
        e.block("stale_binding", path, "supervisor output differs")
    gap_path, gap = pinned_config(e, cfg, "gap_progress", path)
    repair_path, repair = pinned_config(e, cfg, "gap_repairs", path)
    intake = gap["intake"]
    gap_reader = intake["reader"]["revision"]
    if not hex_pin(gap_reader, 40):
        e.block("missing_pin", gap_path, "gap intake reader revision is missing")
    if (absolute(gap["store"]).resolve() != store
            or absolute(gap["stop_marker"]).resolve() != guard / "Stop.json"
            or intake["revision"] != cfg["revision"]):
        e.block("stale_binding", gap_path, "gap intake revision, store or stop marker differs")
    if absolute(repair["gap_config"]).resolve() != gap_path:
        e.block("stale_binding", repair_path, "repair config is bound to another gap config")
    registry_path = absolute(repair["registry_config"])
    registry, raw = e.read(registry_path)
    e.check_pin(registry_path, repair.get("registry_sha256"), raw)
    if registry["reader_revision"] != gap_reader:
        e.block("stale_binding", registry_path, "registry and intake reader revisions differ")
    if "owner_repo" in registry:
        e.check_pin(absolute(registry["guard"]), registry.get("guard_sha256"))
    if type(repair["max_calls"]) is not int or repair["max_calls"] < 2:
        e.block("budget_ambiguous", repair_path, "invalid paid call ceiling")
    for name, spec in cfg["workers"].items():
        e.inspect(name, worker_pin, guard, spec)
    return cfg, repair, registry, gap_reader, raw_hash


# Validate the supervisor's per-worker configuration pins.
def worker_pin(e, guard, spec):
    path = (guard / spec["config"]).resolve()
    if not path.is_relative_to(guard):
        raise ValueError("worker configuration escapes the guard")
    e.check_pin(path, spec.get("config_sha256"))
    if not hex_pin(spec.get("revision"), 40):
        e.block("missing_pin", path, "worker revision must be a full commit ID")


# Verify the bytes the supervisor will read for each configured child.
def pinned_config(e, owner, key, path):
    spec = owner.get(key)
    if not isinstance(spec, dict):
        e.block("missing_pin", path, f"missing {key} config and SHA-256")
        raise ValueError(f"cannot inspect {key}")
    child = absolute(spec["config"]).resolve()
    value, raw = e.read(child)
    e.check_pin(child, spec.get("sha256"), raw)
    return child, value


# Bind candidate approval to both rollout programs and configured repair commands.
def candidate_pins(e, candidate_path, candidate, approval_path):
    cfg, repair, _, _, raw = candidate
    approval, _ = e.read(approval_path)
    e.check_pin(candidate_path, approval.get("config_sha256"), raw)
    if approval.get("revision") != cfg["revision"]:
        e.block("stale_binding", approval_path, "approved and candidate revisions differ")
    source = absolute(approval["checkout"]) / AUTHORING
    for role, relative in (("supervisor", "SuperviseResearch.py"),
                           ("controller", "Independent/GapModelRepair.py"),
                           ("exporter", "Independent/GapRepairLink.py")):
        e.check_pin(source / relative, approval.get(f"{role}_sha256"))
    for role, key in (("dispatcher", "dispatcher"), ("provider", "agent_command")):
        argv = repair[key]
        if not isinstance(argv, list) or not argv or not all(isinstance(arg, str) and arg for arg in argv):
            raise ValueError(f"invalid {key} argv")
        e.check_pin(absolute(argv[-1]), approval.get(f"{role}_sha256"))


# Verify the operator fence, stopped report, hold states, and guard ownership.
def supervisor(e, live, cfg, stop_reason):
    guard = live / "Guard"
    marker, _ = e.read(guard / "Stop.json")
    if marker != {"reason": stop_reason}:
        e.block("hold", guard / "Stop.json", "stop marker belongs to another operation")
    report_path = live / "Output/Supervisor.json"
    report, _ = e.read(report_path)
    if report.get("status") != "stopped":
        e.block("active_worker", report_path, "supervisor has not reported stopped")
    if report.get("config") != digest(cfg) or report.get("snapshot") != cfg["snapshot"]:
        e.block("stale_binding", report_path, "stopped report does not match the current config and guard")
    stopped_at = e.stamps[report_path][2] / 1e9
    if stopped_at < e.stamps[guard / "Stop.json"][2] / 1e9:
        e.block("unknown", report_path, "stopped report predates the stop marker")
    pids = {report.get("pid")}
    if type(report.get("pid")) is not int or report["pid"] <= 0:
        e.block("unknown", report_path, "supervisor PID missing")
    for name, row in report["workers"].items():
        if row.get("state") == "held":
            e.block("hold", report_path, f"{name} reports held")
        if "pid" in row:
            pids.add(row["pid"])
    attempts_path = live / "Output/Attempts.json"
    attempts, _ = e.read(attempts_path, optional=True)
    for row in attempts.values():
        if "pid" in row:
            pids.add(row["pid"])
    return pids, stopped_at


# Require a fresh, complete Windows inventory and reject live or unverifiable workers.
def processes(e, path, live, observed, max_age, extra):
    data, _ = e.read(path)
    taken = data["captured_at"]
    if (data.get("complete") is not True or not timestamp(taken)
            or not -2 <= time.time() - taken <= max_age):
        e.block("unknown", path, "process inventory is incomplete or stale")
    if observed and timestamp(taken) and taken < observed[1]:
        e.block("unknown", path, "process inventory predates the stopped report")
    tracked = observed[0] if observed else set()
    markers = tuple(normalized(value) for value in (live, *WORKERS, *extra))
    if not isinstance(data["processes"], list) or not data["processes"]:
        raise ValueError("complete Windows process inventory must contain rows")
    seen = set()
    for row in data["processes"]:
        pid, name, command = row["ProcessId"], row["Name"], row["CommandLine"]
        if type(pid) is not int or pid < 0 or pid in seen or not isinstance(name, str) or not name:
            raise ValueError("invalid or duplicate process identity")
        if command is not None and not isinstance(command, str):
            raise ValueError(f"invalid command line for PID {pid}")
        seen.add(pid)
        if (pid in tracked or name.casefold() in {"codex.exe", "sldworks.exe"}
                or any(marker in normalized(command or "") for marker in markers)):
            e.block("active_worker", path, f"possible rollout worker PID {pid} ({name})")
        elif not command and (re.fullmatch(r"python(?:[0-9]+(?:\.[0-9]+)*)?w?\.exe", name.casefold())
                              or name.casefold() in {"py.exe", "pwsh.exe", "powershell.exe", "cmd.exe"}):
            e.block("unknown", path, f"command line unavailable for PID {pid} ({name})")


# Reconcile the raw reservations with the observer and preserve the configured cap.
def budget(e, store, report_path, current_cap, candidate_cap, stopped_at, max_age):
    path = store / "GapRepairBudget.json"
    rows, raw = e.read(path, list)
    jobs = set()
    spent = 0
    previous_start = 0
    for index, row in enumerate(rows):
        job, started = row["job"], row["started"]
        if not isinstance(job, str) or not re.fullmatch(r"gap-[0-9a-f]{64}", job) or not timestamp(started):
            raise ValueError(f"invalid reservation identity at row {index}")
        jobs.add(job)
        reserved, calls = row["reserved"], row["calls"]
        if started <= previous_start or type(reserved) is not int or reserved != 2:
            e.block("budget_ambiguous", path, f"invalid or nonmonotonic reservation at row {index}")
        previous_start = started
        if calls is None:
            e.block("budget_unsettled", path, f"reservation {index} has unrecorded calls")
        elif type(calls) is not int or not 0 <= calls <= 2:
            e.block("budget_ambiguous", path, f"reservation {index} has an invalid call count")
        else:
            spent += calls
    if type(current_cap) is int and type(candidate_cap) is int:
        if candidate_cap != current_cap or spent > current_cap:
            e.block("budget_ambiguous", path, "candidate changes the call ceiling or settled calls exceed it")
        elif current_cap - spent < 2:
            e.block("hold", path, "insufficient allowance for the next paired attempt")
    e.inspect(report_path, observer, report_path, rows, raw, stopped_at, max_age)
    return jobs


# Check the fresh observer report against the exact reservation ledger bytes.
def observer(e, path, rows, raw, stopped_at, max_age):
    report, _ = e.read(path)
    updated = report.get("updated")
    if (not timestamp(updated) or not -2 <= time.time() - updated <= max_age
            or (stopped_at is not None and updated < stopped_at)):
        e.block("unknown", path, "cost report must be fresh and observed after stop")
    if report.get("budget_sha256") != raw:
        e.block("stale_binding", path, "observer and budget hashes differ")
    if report.get("status") not in {"observed", "no usage", "review"}:
        e.block("unknown", path, "cost observer status unavailable or unknown")
    reservations, records, unmatched = report["reservations"], report["records"], report["unmatched_logs"]
    if not all(isinstance(value, list) for value in (reservations, records, unmatched)):
        raise ValueError("invalid cost observer arrays")
    if (report["status"] == "review" or unmatched
            or any("hold" in row or row.get("outcome") == "unfinished" for row in reservations + records)):
        e.block("budget_ambiguous", path, "observer found held, unfinished or unmatched cost evidence")
    if len(rows) != len(reservations) or any(
        any(saved.get(key) != original[key] or key not in saved for key in ("job", "started", "reserved", "calls"))
        for original, saved in zip(rows, reservations)
    ):
        e.block("budget_ambiguous", path, "observer reservation rows disagree with the budget")
    usage = {}
    for record in records:
        pin = record["usage_sha256"]
        if not hex_pin(pin) or pin in usage:
            e.block("budget_ambiguous", path, "invalid or duplicate usage identity")
            continue
        usage[pin] = record
    linked = set()
    for saved in reservations:
        hashes = saved["usage"]
        if not isinstance(hashes, list) or not all(hex_pin(pin) for pin in hashes):
            raise ValueError("invalid observer usage links")
        total = 0
        for pin in hashes:
            record = usage.get(pin)
            if (pin in linked or record is None or record.get("job") != saved.get("job")
                    or not isinstance(record.get("calls"), list)):
                e.block("budget_ambiguous", path, "usage lacks unique attribution to a reservation")
            else:
                total += len(record["calls"])
            linked.add(pin)
        if saved.get("calls") != total:
            e.block("budget_ambiguous", path, "attributed usage disagrees with settled calls")
    if linked != usage.keys() or (report["status"] == "no usage" and records) or (report["status"] == "observed" and not records):
        e.block("budget_ambiguous", path, "observer status or usage roster disagrees with its reservations")


# Surface native pause files and active provider retry windows.
def holds(e, root):
    pause = root / "PauseRepairs.json"
    if e.stamp(pause) is not None:
        e.block("hold", pause, "operator paused repairs")
    retry_path = root / "Repairs/ProviderRetry.json"
    retry, raw = e.read(retry_path, optional=True)
    if raw is not None:
        if not timestamp(retry.get("after")) and retry.get("after") != 0:
            raise ValueError("missing or invalid retry expiry")
        if retry["after"] > time.time():
            e.block("hold", retry_path, "provider retry delay is active")


# Verify ticket identities and terminal receipts without replaying or collecting work.
def ticket(e, binding_path, store, candidate_reader):
    binding, _ = e.read(binding_path)
    recipe, identity = binding["recipe"], binding["id"]
    if not isinstance(recipe, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", recipe) or not hex_pin(identity, 24):
        raise ValueError("invalid ticket identity or recipe")
    target = absolute(binding["output"])
    if target.parent != store / "gap-repairs" or target.resolve() != target:
        e.block("stale_binding", binding_path, "ticket output is redirected or outside the gap store")
        return None
    path = target / "Repairs" / recipe / "Ticket.json"
    item, raw = e.read(path)
    job = item["gap"]["job"]
    if not isinstance(job, str) or not re.fullmatch(r"gap-[0-9a-f]{64}", job):
        raise ValueError("invalid ticket job ID")
    computed = hashlib.sha256(json.dumps({key: value for key, value in item.items() if key != "id"},
                                         sort_keys=True).encode()).hexdigest()[:24]
    reader = binding["reader_commit"]
    if (item["id"] != identity or computed != identity or raw != binding["ticket_sha256"]
            or not hex_pin(binding.get("manifest_sha256"))
            or item.get("recipe") != recipe or target.name not in {job, job[:24]} or binding_path.parent.name not in {job, job[:24]}
            or absolute(binding["registry_config"]) != target / "RegistryQualification.json"
            or not hex_pin(reader, 40) or item["reader_commit"] != reader
            or not hex_pin(binding.get("owner_commit"), 40) or item["owner_commit"] != binding["owner_commit"]):
        e.block("stale_binding", binding_path, "ticket ID, bytes, job paths, manifest pin or revisions differ")
    registry, _ = e.read(target / "RegistryQualification.json")
    if registry["reader_revision"] != reader or absolute(registry["output"]) != target:
        e.block("stale_binding", target, "isolated registry and ticket binding differ")
    result_path = binding_path.with_name("repair-result.json")
    result, _ = e.read(result_path, optional=True)
    if result.get("status") not in FINAL:
        e.block("outstanding_ticket", result_path, f"{job} has no terminal receipt")
        if candidate_reader and reader != candidate_reader:
            e.block("stale_binding", binding_path, "outstanding ticket uses a different candidate reader")
    elif (result.get("ticket") != identity or result.get("ticket_sha256") != raw or result.get("job") != job
          or result.get("base") != reader or result.get("gap") != item["gap"]["id"]
          or result.get("source_hashes") != item["gap"]["source_hashes"]):
        e.block("stale_binding", result_path, "terminal receipt belongs to different ticket evidence")
    return job, target


# Scan direct ticket and output directories, including orphaned partial publications.
def tickets(e, store, jobs, candidate_reader):
    bound_jobs, bound_targets = set(), set()
    for parent in (store / "gap-attempts", store / "gap-repairs"):
        if e.stamp(parent) is None:
            continue
        for child in parent.iterdir():
            if child.name.startswith("."):
                e.block("unknown", child, "partial publication present")
                continue
            if not child.is_dir():
                continue
            if child.resolve() != child:
                e.block("stale_binding", child, "redirected ticket directory")
                continue
            if parent.name == "gap-repairs":
                e.inspect(child, holds, child)
                if child not in bound_targets:
                    e.block("stale_binding", child, "repair output has no verified binding")
            else:
                path = child / "repair-ticket.json"
                if e.stamp(path) is None:
                    e.block("stale_binding", child, "attempt has no ticket binding")
                    continue
                verified = e.inspect(path, ticket, path, store, candidate_reader)
                if verified:
                    job, target = verified
                    if job in bound_jobs or target in bound_targets:
                        e.block("stale_binding", path, "duplicate binding")
                    bound_jobs.add(job)
                    bound_targets.add(target)
    for job in sorted(jobs - bound_jobs):
        e.block("stale_binding", store, f"reservation has no verified ticket for {job}")


# Keep each operator input explicit and emit structured blockers to stdout.
def main():
    parser = argparse.ArgumentParser(description="Read-only Windows supervisor rollout preflight.", allow_abbrev=False)
    for option in ("live-root", "candidate-config", "approval", "processes", "cost-report"):
        parser.add_argument(f"--{option}", type=Path, required=True)
    parser.add_argument("--stop-reason", required=True)
    parser.add_argument("--worker-marker", action="append", default=[])
    args = parser.parse_args()
    if not args.stop_reason.strip() or any(not marker.strip() for marker in args.worker_marker):
        parser.error("stop reason and worker markers must be nonempty")
    e = Evidence()
    live = args.live_root.resolve()
    guard, output, store = live / "Guard", live / "Output", live / "Store"
    guard_path = guard / "Status.json"
    state = e.inspect(guard_path, read_guard, guard_path)
    current_path = guard / "SupervisorConfig.json"
    current = e.inspect(current_path, configuration, current_path, guard, output, store, state)
    candidate_path = args.candidate_config.resolve()
    if candidate_path == current_path.resolve():
        e.block("stale_binding", candidate_path, "candidate and current config are the same path")
    candidate = e.inspect(candidate_path, configuration, candidate_path, guard, output, store, state)
    if candidate:
        e.inspect(args.approval, candidate_pins, candidate_path, candidate, args.approval)
    observed = e.inspect(output, supervisor, live, current[0], args.stop_reason) if current else None
    markers = list(args.worker_marker)
    for side in (current, candidate):
        if side:
            for key in ("dispatcher", "agent_command"):
                argv = side[1].get(key)
                if isinstance(argv, list) and argv and isinstance(argv[-1], str):
                    markers.append(argv[-1])
    e.inspect(args.processes, processes, args.processes, live, observed, 120, markers)
    for side in (current, candidate):
        if side:
            e.inspect("registry output", registry_holds, side[2])
    e.inspect(store, repair_holds, store / "GapRepairs.json")
    jobs = e.inspect(store, budget, store, args.cost_report, current[1]["max_calls"] if current else None,
                     candidate[1]["max_calls"] if candidate else None, observed[1] if observed else None, 300)
    e.inspect(store, tickets, store, jobs or set(), candidate[3] if candidate else None)
    report = e.finish()
    print(json.dumps(report, indent=2))
    return 2 if report["blocker_count"] else 0


# Require the guard state expected by the pinned supervisor entry point.
def read_guard(e, path):
    state, raw = e.read(path)
    if (state.get("status") not in {"settled", "failed"} or state.get("pending_capture_batches") != 0
            or state.get("reason") != "no eligible progress-qualified successor cohort"):
        e.block("hold", path, "guard state or capture admissions have not settled")
    return raw


# Inspect explicit holds in the last supervisor-dispatched repair pass.
def repair_holds(e, path):
    report, _ = e.read(path)
    if report.get("status") not in {"ready", "waiting", "held"}:
        e.block("unknown", path, "repair pass status unavailable or unknown")
    if report.get("status") == "held":
        e.block("hold", path, "repair pass reported held")
    for row in report.get("gaps", []):
        if row.get("status") == "held":
            e.block("hold", path, f"repair pass held {row.get('job', 'unknown job')}")


# Report unknown registry paths alongside known operator and retry holds.
def registry_holds(e, registry):
    root = absolute(registry["output"])
    stamp = e.stamp(root)
    if stamp is None or not stat.S_ISDIR(stamp[-1]):
        raise ValueError(f"registry output directory unavailable at {root}")
    holds(e, root)


if __name__ == "__main__":
    raise SystemExit(main())
