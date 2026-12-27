# SPDX-License-Identifier: MIT
from hashlib import file_digest
import os
from pathlib import Path
import stat

if __package__:
    from .TrainingScopePrecheck import Require, path_info, stamp
else:
    from TrainingScopePrecheck import Require, path_info, stamp


def CheckRoster(root, expected, actual):
    expected = {Path(path) for path in expected}
    missing, extra = expected - actual, actual - expected
    Require(not missing and not extra,
            f"training custody roster changed at {root}: "
            f"missing={sorted(map(str, missing))}; extra={sorted(map(str, extra))}")


def RaiseScanError(error):
    raise error


def RealDirectory(path):
    info = path.lstat()
    Require(not stat.S_ISLNK(info.st_mode) and not getattr(info, "st_file_attributes", 0) & 0x400,
            f"redirected training custody directory: {path}")
    return stat.S_ISDIR(info.st_mode)


def Reports(root):
    reports = set()
    for folder, directories, files in root.walk(on_error=RaiseScanError):
        for name in directories:
            Require(RealDirectory(folder / name), f"changed training custody directory: {folder / name}")
        reports.update(folder / name for name in (*directories, *files)
                       if Path(name).match("Report.json"))
    return reports


def Checkpoints(root):
    paths = set()
    for child in root.iterdir():
        if RealDirectory(child):
            paths.update(path for path in child.iterdir() if path.match("*.json"))
    return paths


def CheckTrainingCustodyLocations(roster):
    Require(isinstance(roster, dict) and type(roster.get("version")) is int and roster["version"] == 1,
            "baseline lacks training custody roster, freeze again before validation")

    def paths(values):
        return isinstance(values, list) and all(isinstance(v, str) and Path(v).is_absolute() for v in values)

    Require(paths(roster.get("directories")) and paths(roster.get("absent")),
            "invalid training custody locations")
    for group in ("receipts", "checkpoints", "reports"):
        mapping = roster.get(group)
        Require(isinstance(mapping, dict) and all(
            isinstance(name, str) and Path(name).is_absolute() and paths(values)
            for name, values in mapping.items()), "invalid training custody " + group)

    for name in roster["absent"]:
        path = Path(name)
        Require(path_info(path, "training custody absence", optional=True) is None,
                f"unexpected training custody path: {path}")
    for name in roster["directories"]:
        path_info(Path(name), "training custody directory", directory=True)
    for name, expected in roster["receipts"].items():
        root = Path(name)
        CheckRoster(root, expected, {path for path in root.iterdir() if path.match("*.json")})
    for name, expected in roster["checkpoints"].items():
        root = Path(name)
        CheckRoster(root, expected, Checkpoints(root))
    for name, expected in roster["reports"].items():
        root = Path(name)
        CheckRoster(root, expected, Reports(root))


def CheckTrainingCustody(record):
    if "training_custody" not in record and "training_custody_roster" not in record:
        return {}
    Require("training_custody" in record, "baseline lacks training custody link")
    roster = record.get("training_custody_roster")
    CheckTrainingCustodyLocations(roster)
    files = roster["files"]
    Require(all(record["pins"].get(name) == expected for name, expected in files.items()),
            "training custody pins disagree with the frozen pins")
    from InspectExposureBackup import companions
    ledgers = [Path(name) for name in files if Path(name).name.casefold() == "ledger.sqlite3"]
    for ledger in ledgers:
        companions(ledger)
    before = {name: stamp(path_info(Path(name), "training custody file")) for name in files}
    for name, expected in files.items():
        path = Path(name)
        with path.open("rb") as stream:
            opened = stamp(os.fstat(stream.fileno()))
            Require(opened[:-1] == before[name][:-1], f"training custody file changed before read: {path}")
            observed = file_digest(stream, "sha256").hexdigest()
            Require(stamp(os.fstat(stream.fileno())) == opened, f"training custody file changed during read: {path}")
        Require(stamp(path_info(path, "training custody file")) == before[name] and observed == expected,
                f"training custody file changed: {path}")
    for ledger in ledgers:
        companions(ledger)
    return files


def PersistTrainingCustody(record, custody):
    files = {path: expected for path, expected in custody["files"].items()
             if path != custody["evidence_database"]}
    files[custody["inventory"]] = custody["summary"]["inventory_sha256"]
    receipts = {}
    for paths in custody["receipts"].values():
        root = str(next(iter(sorted(paths))).parent)
        expected = sorted(map(str, paths))
        Require(receipts.setdefault(root, expected) == expected, f"conflicting training receipt rosters: {root}")
    checkpoints = {str(root): sorted(str(path) for path in files
                                     if path.parent.parent == root and path.match("*.json"))
                   for root in sorted(custody["checkpoint_roots"])}
    reports = {str(root): sorted(str(path) for path in files
                                  if root in path.parents and path.match("Report.json"))
               for root in sorted(custody["report_roots"])}
    directories = custody["directories"] | custody["report_roots"] | set(custody["checkouts"])
    roster = dict(version=1, files={str(path): files[path] for path in sorted(files)},
                  directories=sorted(map(str, directories)), absent=sorted(map(str, custody["absent"])),
                  receipts=receipts, checkpoints=checkpoints, reports=reports)
    pins = record["pins"]
    Require(all(pins.get(name, expected) == expected for name, expected in roster["files"].items()),
            "freeze inputs differ from training custody pins")
    update = dict(pins=pins | roster["files"], training_custody=custody["summary"],
                  training_custody_roster=roster)
    CheckTrainingCustody(update)
    record.update(update)
