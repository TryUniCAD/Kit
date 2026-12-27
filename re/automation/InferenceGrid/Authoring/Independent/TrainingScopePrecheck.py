# SPDX-License-Identifier: MIT
from argparse import ArgumentParser
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import sys

# This identifies the freeze source whose location rules this tool implements.
PRODUCER = "5f23e121926e6915d2e0801024ef7b7d2a641dc5"

# These are evidence names, even if a caller supplies them as configuration.
EVIDENCE_NAMES = frozenset({"status.json", "authoringplan.json", "catalogueresult.json", "report.json",
                            "enabled.json", "progresscapturerequest.json"})


# A missing or ambiguous required input must hold the location precheck.
def Require(condition, reason):
    if not condition:
        raise ValueError(reason)


# Reuse the duplicate-key guard from the pinned FrozenReadiness metadata reader.
def ObjectPairs(pairs):
    result = {}
    for key, value in pairs:
        Require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


# Reuse the finite-JSON guard from the pinned FrozenReadiness metadata reader.
def RejectConstant(value):
    raise ValueError("nonfinite JSON value: " + value)


# A strict lowercase pin keeps file digests and Git revisions unambiguous.
def pin(value, length, role):
    Require(isinstance(value, str) and re.fullmatch(r"[a-f0-9]{%d}" % length, value),
            f"invalid {role} pin")
    return value


# A relative path is supported only for worker configurations, whose base is fixed by the producer.
def location(value, role, base=None):
    Require(isinstance(value, str) and value and not any(ord(c) < 32 for c in value),
            f"invalid {role} path")
    path = Path(value)
    parts = re.split(r"[/\\]" if os.name == "nt" else "/", value)
    Require(not {".", ".."}.intersection(parts), f"ambiguous {role} path")
    if base is not None and not path.anchor:
        path = base / path
    Require(path.is_absolute() and path.parent != path, f"expected an absolute {role} path below a root")
    if os.name == "nt":
        Require(re.fullmatch(r"[A-Za-z]:", path.drive) and not os.path.isreserved(path),
                f"expected a local drive path for {role}")
    return path


# Check only the explicitly named path and its ancestors, with no directory enumeration.
def path_info(path, role, directory=False, optional=False):
    if os.name == "nt":
        import ctypes

        Require(ctypes.windll.kernel32.GetDriveTypeW(path.anchor) == 3, f"expected a fixed local drive for {role}")
    parts = (*reversed(path.parents), path)
    for part in parts:
        try:
            info = part.lstat()
        except FileNotFoundError:
            if optional:
                return None
            raise ValueError(f"missing {role} location: {path}") from None
        Require(not stat.S_ISLNK(info.st_mode) and not getattr(info, "st_file_attributes", 0) & 0x400,
                f"redirected {role} location: {part}")
        if part != path or directory:
            Require(stat.S_ISDIR(info.st_mode), f"expected a directory for {role}: {part}")
        else:
            Require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                    f"expected a regular file without links for {role}: {path}")
    Require(path.resolve(strict=True) == path, f"aliased {role} location: {path}")
    return info


# Stable file metadata around a read detects ordinary replacement and concurrent edits.
def stamp(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


# Only the explicit inventory and pinned configuration JSON pass through this reader.
def metadata(path, expected, role):
    Require(path.suffix.casefold() == ".json" and path.name.casefold() not in EVIDENCE_NAMES,
            f"expected configuration JSON for {role}, outside known evidence filenames")
    before = path_info(path, role)
    limit = 4 * 1024 * 1024
    Require(before.st_size <= limit, f"{role} exceeds the metadata size limit")
    with path.open("rb") as stream:
        opened = stamp(os.fstat(stream.fileno()))
        Require(opened[:-1] == stamp(before)[:-1], f"{role} changed before read")
        raw = stream.read(limit + 1)
        Require(stamp(os.fstat(stream.fileno())) == opened, f"{role} changed during read")
    Require(len(raw) <= limit and stamp(path_info(path, role)) == stamp(before), f"{role} changed during read")
    Require(sha256(raw).hexdigest() == expected, f"{role} SHA-256 differs")
    return mapping(json.loads(raw, object_pairs_hook=ObjectPairs, parse_constant=RejectConstant), role)


# JSON object shape checks keep missing fields distinct from arbitrary containers.
def mapping(value, role):
    Require(isinstance(value, dict), f"expected an object for {role}")
    return value


# Canonical path keys prevent two spellings from supplying competing custody entries.
def path_pins(value, length, role):
    result = {}
    for name, identity in mapping(value, role).items():
        path = location(name, role)
        Require(path not in result, f"duplicate {role} location: {path}")
        result[path] = pin(identity, length, role)
    return result


# Keep duplicates visible even where the freeze would silently collapse an input list.
def paths(value, role):
    Require(isinstance(value, list), f"expected a path list for {role}")
    result = {location(item, role) for item in value}
    Require(len(result) == len(value), f"duplicate {role} location")
    return result


# Check that a required exact file has custody coverage before checking its filesystem metadata.
def file_pin(files, path, role, expected=None):
    Require(path in files, f"missing custody entry for {role}: {path}")
    actual = files[path]
    Require(expected is None or actual == expected, f"conflicting custody pin for {role}: {path}")
    path_info(path, role)
    return actual


# Compare declared checkout revisions without invoking Git or scanning checkout directories.
def checkout(checkouts, path, expected, role):
    Require(checkouts.get(path) == pin(expected, 40, role), f"missing or conflicting {role} checkout: {path}")
    path_info(path, role, directory=True)
    return path, expected


# Optional producer inputs are checked by exact name when present.
def optional_file(files, path, role):
    if path_info(path, role, optional=True) is not None or path in files:
        file_pin(files, path, role)


# A required directory must be named explicitly by the custodian and exist at that location.
def directory(directories, path, role):
    Require(path in directories, f"missing custody entry for {role}: {path}")
    path_info(path, role, directory=True)


# Mirror WorkerExposure without opening plans, reports, controls, or input files.
def configured_roots(config, field_output):
    roots = {field_output, location(config["output"], "worker output")}
    for key in ("prior_challenges", "experiments"):
        if key in config:
            roots.add(location(config[key], key))
    roots.update(paths(config.get("controls", []), "controls"))
    for value in mapping(config.get("inputs", {}), "worker inputs").values():
        parent = location(value, "worker input").parent
        Require(parent.parent != parent, "worker input would make the freeze scan a filesystem root")
        roots.add(parent)
    return roots


# Use the custodian's path-only status projection to check named cohort locations.
def check_cohorts(scope, files, directories):
    cohorts = mapping(scope["cohorts"], "cohort scope")
    Require(cohorts, "empty training cohort projection")
    names = set()
    for name, item in cohorts.items():
        run = location(name, "cohort run")
        key = run.name.casefold() if os.name == "nt" else run.name
        Require(key not in names, f"ambiguous cohort basename: {run.name}")
        names.add(key)
        directory(directories, run, "cohort run")
        plan = pin(item["authoring_plan_sha256"], 64, "authoring plan")
        file_pin(files, run / "AuthoringPlan.json", "authoring plan", plan)
        result = run / "CatalogueResult.json"
        replay = item["replay_sources"]
        Require(type(replay) is bool, "cohort replay_sources must be true or false")
        if replay:
            file_pin(files, result, "catalogue result")
            directory(directories, run / "Store", "controller store")
            directory(directories, run / "Store" / "objects", "controller object root")
            file_pin(files, run / "Store" / "ledger.sqlite3", "controller ledger")
        else:
            optional_file(files, result, "catalogue result")
        checkpoints = run / "NativeCheckpoints"
        if checkpoints in directories or path_info(checkpoints, "checkpoint root", directory=True, optional=True) is not None:
            directory(directories, checkpoints, "checkpoint root")
    return len(cohorts)


# Match the supplied registry projection and supervisor worker settings without running Index or RuleRoster.
def check_workers(settings, guard, scope, supplements, roster, files, directories, checkouts, field_output, field_sdk):
    workers = mapping(settings["workers"], "supervisor workers")
    registered = scope["registered_workers"]
    Require(isinstance(registered, list) and registered and all(isinstance(w, str) and w for w in registered),
            "missing registered workers in the custody scope")
    names = set(registered)
    registry_types = {"learning", "diameter", "precision", "resolved", "switches", "collision"}
    if "tangent" in settings:
        registry_types.add("tangent")
        Require("tangent" in names, "custodian scope omits the configured tangent registration")
    Require(len(names) == len(registered) and names <= workers.keys() and names <= registry_types,
            "missing or ambiguous registered worker configuration")
    receipts_by_worker = mapping(scope["receipt_files"], "receipt file scope")
    Require(receipts_by_worker.keys() == names, "receipt scope must name exactly the registered workers")
    if "resolved" in names:
        progress = location(workers["dimensions"]["progress"], "resolution parent progress")
        file_pin(files, progress, "resolution parent progress")
    if "collision" in names:
        parent = location(workers["collision"]["parent"], "collision parent")
        file_pin(files, parent, "collision parent")
    Require(supplements.keys() == roster.keys() == names,
            "selection and custody report roots must each name exactly the registered workers")
    for name, spec in workers.items():
        for key in ("progress", "parent"):
            if key in spec:
                path = location(spec[key], f"{name} {key}")
                if key == "progress" and name in names:
                    file_pin(files, path, f"{name} progress")
                else:
                    optional_file(files, path, f"{name} {key}")
    readers, roots = {field_sdk}, set()
    for name in sorted(names):
        spec = workers[name]
        Require("progress" in spec, f"missing {name} progress configuration")
        receipts = location(spec["receipts"], f"{name} receipts")
        directory(directories, receipts, f"{name} receipts")
        listed = paths(receipts_by_worker[name], f"{name} receipt files")
        Require(receipts / "Enabled.json" in listed, f"missing {name} enabled rule roster in receipt scope")
        for receipt in sorted(listed):
            Require(receipt.parent == receipts and receipt.suffix.casefold() == ".json",
                    f"{name} receipt must be a JSON file directly in its configured receipts directory")
            file_pin(files, receipt, f"{name} receipt")
            if name == "collision" and receipt != receipts / "Enabled.json":
                token = receipt.name.split(".")[0]
                Require(token, "missing collision proof token")
                request = parent.parent / "Challenges" / token / "ProgressCaptureRequest.json"
                file_pin(files, request, "collision challenge request")
        path = location(spec["config"], f"{name} configuration", guard)
        expected = pin(spec["config_sha256"], 64, f"{name} configuration")
        config = metadata(path, file_pin(files, path, f"{name} configuration", expected), f"{name} configuration")
        worker_root = location(spec["root"], f"{name} checkout")
        checkout(checkouts, worker_root, spec["revision"], f"{name} worker")
        pins = mapping(config["pins"], f"{name} pins")
        Require(pins.get("runner", spec["revision"]) == spec["revision"], f"{name} runner pin differs")
        sdk = location(config["reader"], f"{name} reader checkout")
        readers.add(checkout(checkouts, sdk, pins["reader"], f"{name} reader"))
        required = configured_roots(config, field_output) | paths(supplements[name], f"{name} supplemental roots")
        supplied = paths(roster[name], f"{name} custody report roots")
        missing, extra = required - supplied, supplied - required
        Require(not missing and not extra,
                f"{name} report roots differ. missing={sorted(map(str, missing))}; extra={sorted(map(str, extra))}")
        roots.update(supplied)
    Require(len(readers) == 1, "registered workers must share one reader checkout and revision")
    return names, roots


# Distinct recursively scanned report roots must not overlap or resolve to the same directory.
def check_report_roots(roots):
    seen = set()
    for root in sorted(roots):
        Require(roots.isdisjoint(root.parents), f"nested report root: {root}")
        stat_info = path_info(root, "report root", directory=True)
        identity = stat_info.st_dev, stat_info.st_ino
        Require(identity not in seen, f"aliased report root: {root}")
        seen.add(identity)


# Bind selection and configuration coverage to one independently fingerprinted custody inventory.
def training_scope(args):
    inventory_path = location(args.inventory, "inventory")
    inventory_pin = pin(args.inventory_sha256, 64, "inventory")
    inventory = metadata(inventory_path, inventory_pin, "inventory")
    Require(type(inventory["version"]) is int and inventory["version"] == 1
            and inventory["producer_revision"] == PRODUCER, "unsupported inventory version or producer revision")
    Require(inventory["training_only"] is True, "custodian inventory must declare training-only scope")
    provenance = inventory["provenance"]
    Require(isinstance(provenance, str) and provenance.strip(), "missing custodian provenance")
    pin(inventory["recovery_inventory_sha256"], 64, "recovery inventory")
    files = path_pins(inventory["files"], 64, "file")
    directories = paths(inventory["directories"], "directory")
    checkouts = path_pins(inventory["checkouts"], 40, "checkout")
    scope = mapping(inventory["scope"], "freeze scope")
    selection_path = location(args.selection, "freeze selection")
    selection = metadata(selection_path, file_pin(files, selection_path, "freeze selection"), "freeze selection")
    supervisor = location(selection["supervisor"], "supervisor configuration")
    settings = metadata(supervisor, file_pin(files, supervisor, "supervisor configuration"), "supervisor configuration")
    guard = supervisor.parent
    Require(path_info(guard / "Stop.json", "owner stop marker", optional=True) is None, "owner stop marker present")
    snapshot = pin(settings["snapshot"], 64, "supervisor snapshot")
    Require(scope["status_sha256"] == snapshot, "custodian scope names another supervisor snapshot")
    file_pin(files, guard / "Status.json", "status snapshot", snapshot)
    fields_path = guard / "FieldCycle.json"
    fields = metadata(fields_path, file_pin(files, fields_path, "field cycle"), "field cycle")
    field_output = location(fields["output"], "field output")
    field_reader = location(fields["reader"], "field reader checkout")
    field_sdk = checkout(checkouts, field_reader, fields["pins"]["reader"], "field reader")
    checkout(checkouts, location(selection["runner"], "runner checkout"), settings["revision"], "runner")
    capture = path_pins(scope["capture_checkouts"], 40, "capture checkout")
    Require(capture, "missing capture checkout in custody scope")
    for path, revision in capture.items():
        checkout(checkouts, path, revision, "capture")
    if "tangent" in settings:
        tangent = settings["tangent"]
        file_pin(files, location(tangent["receipt"], "tangent receipt"), "tangent receipt",
                 pin(tangent["sha256"], 64, "tangent receipt"))
    evidence = location(args.evidence_dir, "evidence directory")
    directory(directories, evidence, "evidence directory")
    file_pin(files, evidence / "Exposure.sqlite3", "persistent exposure store")
    cohorts = check_cohorts(scope, files, directories)
    roster = mapping(inventory["report_roots"], "report root roster")
    supplements = mapping(selection["exposure_roots"], "supplemental exposure roots")
    names, roots = check_workers(settings, guard, scope, supplements, roster, files, directories,
                                 checkouts, field_output, field_sdk)
    check_report_roots(roots)
    summary = {"status": "locations_matched", "producer_revision": PRODUCER,
               "inventory_sha256": inventory_pin, "selection_sha256": files[selection_path],
               "workers": sorted(names), "report_root_count": len(roots), "custodian_cohort_count": cohorts}
    runs = {Path(run): item["authoring_plan_sha256"] for run, item in scope["cohorts"].items()}
    catalogue_results = {run / "CatalogueResult.json" for run in runs}
    checkpoint_roots = {run / "NativeCheckpoints" for run in runs}
    optional_worker_files = {Path(spec[key]) for spec in settings["workers"].values()
                             for key in ("progress", "parent") if key in spec}
    absent = ({guard / "Stop.json"} | (catalogue_results | optional_worker_files) - files.keys()
              | checkpoint_roots - directories)
    return dict(summary=summary, inventory=inventory_path, selection=selection_path, files=files,
                cohorts=runs, receipts={name: {Path(path) for path in scope["receipt_files"][name]} for name in names},
                report_roots=roots, checkpoint_roots=checkpoint_roots & directories, absent=absent,
                directories=directories, checkouts=checkouts, evidence_database=evidence / "Exposure.sqlite3")


def precheck(args):
    return training_scope(args)["summary"]


# Emit a local comparison result only, with distinct exit codes for a hold and bad CLI syntax.
def main():
    parser = ArgumentParser(allow_abbrev=False, description="Compare private training custody locations before freeze")
    parser.add_argument("--inventory", required=True)
    parser.add_argument("--inventory-sha256", required=True)
    parser.add_argument("--selection", required=True)
    parser.add_argument("--evidence-dir", required=True)
    args = parser.parse_args()
    try:
        result = precheck(args)
    except (OSError, ValueError, TypeError, KeyError, RecursionError) as error:
        result = {"status": "held", "reason": str(error)}
    print(json.dumps(result, sort_keys=True))
    return 3 if result["status"] == "held" else 0


if __name__ == "__main__":
    sys.exit(main())
