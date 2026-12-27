# SPDX-License-Identifier: MIT

from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import stat
from tempfile import TemporaryDirectory
from types import FunctionType, SimpleNamespace

from InspectExposureBackup import companions
from OperationFields import Require
import ReplayRetained
import ResearchRules
from RuleRoster import RuleRoster
from TrainingScopePrecheck import ObjectPairs, RejectConstant, location, path_info, pin
from TrainingTokens import TrainingTokens


def WithReaders(function, **readers):
    # Give the existing validation code private readers without changing module globals.
    return FunctionType(function.__code__, function.__globals__ | readers, function.__name__,
                        function.__defaults__, function.__closure__)


def RefuseRedirect(path):
    info = path.lstat()
    Require(not stat.S_ISLNK(info.st_mode) and not getattr(info, "st_file_attributes", 0) & 0x400,
            f"redirected training custody location: {path}")
    return info


def Scan(root, pattern, depth=None):
    paths = set()
    path_info(root, "training custody scan root", directory=True)
    remaining = [(root, 1)]
    while remaining:
        folder, level = remaining.pop()
        for path in folder.iterdir():
            info = RefuseRedirect(path)
            if stat.S_ISDIR(info.st_mode) and (depth is None or level < depth):
                remaining.append((path, level + 1))
            if (depth is None or level == depth) and path.match(pattern):
                Require(stat.S_ISREG(info.st_mode), f"non-file training custody entry: {path}")
                paths.add(path)
    return paths


class FreezeMembership:
    def __init__(self, custody, pins):
        self.pins = pins
        self.inventory = custody["inventory"]
        self.expected = dict(custody["files"]) | {self.inventory: custody["summary"]["inventory_sha256"]}
        self.names = {path: path for path in self.expected}
        inventory = self.Json(self.inventory)
        self.report_roots = {
            worker: {location(path, "report root") for path in roots}
            for worker, roots in inventory["report_roots"].items()
        }
        self.replay = {location(run, "cohort run"): item["replay_sources"]
                       for run, item in inventory["scope"]["cohorts"].items()}
        self.directories = {location(path, "custody directory") for path in inventory["directories"]}
        self.receipts = custody["receipts"]
        self.report_paths = {}
        self.checkpoint_paths = {}
        self.catalogues = {}
        self.ledgers = set()
        self.candidates = None

    def Read(self, path, limit=256 * 1024 * 1024, *, identity=None):
        path = location(str(path), "freeze input")
        Require(path in self.expected, f"missing training custody file: {path}")
        path = self.names[path]
        expected = self.expected[path]
        Require(identity is None or expected == identity, f"conflicting training custody pin: {path}")
        path_info(path, "freeze input")
        raw = ReplayRetained.ReadBytes(path, limit)
        Require(sha256(raw).hexdigest() == expected, f"training custody input changed: {path}")
        Require(self.pins.setdefault(str(path), expected) == expected, f"freeze input changed: {path}")
        return raw

    def Json(self, path):
        return json.loads(self.Read(path), object_pairs_hook=ObjectPairs, parse_constant=RejectConstant)

    def Archive(self, path, *, identity):
        return self.Read(path, identity=pin(identity, 64, "reported archive"))

    def Pin(self, path):
        return self.pins[str(self.names[path])]

    def Index(self, settings, guard):
        tangent = WithReaders(ResearchRules.Tangent, ReadBytes=self.Read)
        index = WithReaders(ResearchRules.Index, ReadBytes=self.Read, Load=self.Json, Tangent=tangent)
        return index(settings, guard)

    def RuleRoster(self, settings, registry):
        return WithReaders(RuleRoster, Load=self.Json)(settings, registry)

    def CheckReceipts(self, settings):
        for worker, paths in self.receipts.items():
            root = location(settings["workers"][worker]["receipts"], "receipt root")
            Require(Scan(root, "*.json", 1) == paths,
                    f"actual {worker} receipts differ from training custody scope")

    def CheckWorkerInputs(self, spec):
        for key in ("progress", "parent"):
            if key in spec:
                path = location(spec[key], f"worker {key}")
                present = path_info(path, f"worker {key}", optional=True) is not None
                Require(present == (path in self.expected), f"training custody worker {key} roster differs: {path}")

    def Roster(self, root, pattern, depth=None):
        expected = {
            path for path in self.expected if root in path.parents and path.match(pattern)
            and (depth is None or len(path.relative_to(root).parts) == depth)
        }
        actual = Scan(root, pattern, depth)
        Require(actual == expected,
                f"training custody {pattern} roster differs under {root}. "
                f"unlisted={list(map(str, sorted(actual - expected)))}; "
                f"missing={list(map(str, sorted(expected - actual)))}")
        return sorted(expected)

    def Reports(self, worker, roots):
        Require(roots == self.report_roots[worker], f"actual {worker} report roots differ from training custody scope")
        result = {root: self.Roster(root, "Report.json") for root in sorted(roots)}
        self.report_paths.update(result)
        return result

    def Catalogue(self, run):
        path = run / "CatalogueResult.json"
        present = path_info(path, "catalogue result", optional=True) is not None
        Require(present == (path in self.expected), f"training custody catalogue roster differs: {path}")
        Require(not self.replay[run] or present, f"missing training custody replay catalogue: {path}")
        return path if present else None

    def CheckpointRoster(self, run):
        root = run / "NativeCheckpoints"
        present = path_info(root, "checkpoint root", directory=True, optional=True) is not None
        Require(present == (root in self.directories), f"training custody checkpoint root differs: {root}")
        if present:
            return self.Roster(root, "*.json", 2)
        Require(not any(root in path.parents for path in self.expected),
                f"missing training custody checkpoint root: {root}")
        return []

    def Candidates(self, snapshot):
        if self.candidates is not None:
            return self.candidates
        candidates = WithReaders(ReplayRetained.Candidates, ReadBytes=self.Read)
        for entry in snapshot["cohorts"]:
            run = location(entry["run"], "cohort run")
            self.catalogues[run] = self.Catalogue(run)
            self.checkpoint_paths[run] = self.CheckpointRoster(run)
            if not self.replay[run] and self.catalogues[run] is not None:
                # Check every disabled catalogue independently so global deduplication
                # cannot conceal a source requiring replay.
                groups, _, _ = candidates({"cohorts": [entry]}, None)
                Require(not groups, f"training custody replay_sources=false conflicts with replayable sources: {run}")
        self.candidates = candidates(snapshot, None)
        return self.candidates

    def Checkpoints(self, run):
        result = defaultdict(list)
        for path in self.checkpoint_paths[run]:
            record = self.Json(path)
            if record["exhausted"] is None and len(record["outcomes"]) == 1:
                case, outcome = next(iter(record["outcomes"].items()))
                if outcome is None:
                    result[case].append(path.stem)
        return result

    def Result(self, store, job, kind):
        ledger = store / "ledger.sqlite3"
        companions(ledger)
        image = self.Read(ledger)
        companions(ledger)
        self.ledgers.add(ledger)
        with TemporaryDirectory(prefix="kit-freeze-ledger-") as directory:
            private = Path(directory) / "ledger.sqlite3"
            private.write_bytes(image)

            def open_ledger(name, *, uri):
                Require(name == ledger.as_uri() + "?mode=ro" and uri, "unsupported controller ledger open")
                db = sqlite3.connect(private.as_uri() + "?mode=ro&immutable=1", uri=True)
                try:
                    db.execute("PRAGMA trusted_schema=OFF")
                    db.execute("PRAGMA query_only=ON")
                except BaseException:
                    db.close()
                    raise
                return db

            result = WithReaders(ReplayRetained.Result, Object=self.Object,
                                 sqlite3=SimpleNamespace(Row=sqlite3.Row, connect=open_ledger))
            return result(store, job, kind)

    def Object(self, store, key, limit=16 * 1024 * 1024):
        def read(path, size):
            return self.Read(path, size, identity=key)

        return WithReaders(ReplayRetained.Object, ReadBytes=read)(store, key, limit)

    def Tokens(self, row, checkpoints):
        Require(self.replay[row[0]], f"training custody replay is disabled: {row[0]}")
        return WithReaders(TrainingTokens, Object=self.Object, Result=self.Result)(row, checkpoints)

    def Finish(self, settings):
        self.CheckReceipts(settings)
        for spec in settings["workers"].values():
            self.CheckWorkerInputs(spec)
        for root, paths in self.report_paths.items():
            Require(self.Roster(root, "Report.json") == paths, f"training custody reports changed: {root}")
        for run, path in self.catalogues.items():
            Require(self.Catalogue(run) == path, f"training custody catalogue changed: {run}")
        for run, paths in self.checkpoint_paths.items():
            Require(self.CheckpointRoster(run) == paths, f"training custody checkpoints changed: {run}")
        for path in self.ledgers:
            companions(path)
        for path in list(self.pins):
            self.Read(Path(path))
        for path in self.ledgers:
            companions(path)
