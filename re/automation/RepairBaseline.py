import hmac
import json
import os
import sqlite3
import sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import file_digest, sha256
from importlib.metadata import distributions
from pathlib import Path
from tempfile import TemporaryFile

GIB = 1024**3
CACHE_BYTES = 64 * 1024**2
ENTRY_BYTES = 1024**2


def Encode(value):
    return json.dumps(value, allow_nan=False, sort_keys=True, separators=(",", ":")).encode()


def FileHash(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


class Cache:
    def __init__(self, path, secret, identity):
        self.db = None
        self.secret = secret
        self.identity = sha256(Encode(identity)).hexdigest()
        self.pending = []
        self.pending_bytes = 0
        self.hits = 0
        try:
            if path.resolve() != path or (path.exists() and path.stat().st_nlink != 1):
                return
            self.db = sqlite3.connect(path, timeout=2)
            self.db.execute("PRAGMA trusted_schema=OFF")
            pages = CACHE_BYTES // self.db.execute("PRAGMA page_size").fetchone()[0]
            self.db.execute(f"PRAGMA max_page_count={pages}")
            self.db.execute("CREATE TABLE IF NOT EXISTS entries "
                            "(key BLOB UNIQUE, tag BLOB, payload BLOB)")
        except (OSError, sqlite3.Error):
            self.Close()

    def Close(self):
        if self.db is not None:
            self.db.close()
            self.db = None

    def Key(self, kind, inputs):
        return hmac.digest(self.secret, Encode([self.identity, kind, inputs]), "sha256")

    def Get(self, key):
        if key is None or self.db is None:
            return None
        try:
            row = self.db.execute(
                "SELECT tag, payload FROM entries WHERE key=? AND length(payload)<=? AND length(tag)=32",
                (key, ENTRY_BYTES),
            ).fetchone()
            if row is not None:
                tag, payload = row
                if isinstance(tag, bytes) and isinstance(payload, bytes) and hmac.compare_digest(
                    tag, hmac.digest(self.secret, key + payload, "sha256")
                ):
                    value = json.loads(payload)
                    if isinstance(value, dict):
                        self.hits += 1
                        return value
        except (sqlite3.Error, ValueError):
            return None
        return None

    def Put(self, key, value):
        if key is None or self.db is None:
            return
        payload = Encode(value)
        row_bytes = len(payload) + 128
        if len(payload) <= ENTRY_BYTES and self.pending_bytes + row_bytes <= CACHE_BYTES // 4:
            self.pending.append((key, hmac.digest(self.secret, key + payload, "sha256"), payload))
            self.pending_bytes += row_bytes

    def Flush(self):
        if not self.pending or self.db is None:
            return
        try:
            with self.db:
                self.db.execute("BEGIN IMMEDIATE")
                pages = self.db.execute("PRAGMA page_count").fetchone()[0]
                free = self.db.execute("PRAGMA freelist_count").fetchone()[0]
                size = self.db.execute("PRAGMA page_size").fetchone()[0]
                if (pages - free) * size + self.pending_bytes >= CACHE_BYTES * 3 // 4:
                    self.db.execute("DELETE FROM entries WHERE rowid IN "
                                    "(SELECT rowid FROM entries ORDER BY rowid LIMIT 4096)")
                self.db.executemany("INSERT OR REPLACE INTO entries VALUES (?, ?, ?)", self.pending)
        except sqlite3.Error:
            self.Close()
        finally:
            self.pending.clear()
            self.pending_bytes = 0


def VerifyPins(owner, reader, owner_revision, reader_revision):
    from RepairVerification import Git, Sha

    for root, pin in ((owner, owner_revision), (reader, reader_revision)):
        if (Git(root, "rev-parse", "HEAD").stdout.strip() != Sha(pin)
                or Git(root, "--no-optional-locks", "status", "--porcelain").stdout):
            raise ValueError(f"baseline requires a clean checkout at {pin}")


def RuntimeIdentity():
    binaries = sorted({sys.executable, sys._base_executable})
    packages = sorted((item.metadata.get("Name") or "", item.version or "") for item in distributions())
    return [sys.version, list(sys.path), [(name, FileHash(Path(name))) for name in binaries], packages]


def StageInputs(snapshot, recipe, plan, files):
    receipts = []
    try:
        for role in plan["cases"]:
            path = snapshot / "Captures" / recipe / (role + ".json")
            if path.resolve(strict=True) != path:
                return None
            receipt = json.loads(path.read_bytes())
            for archive in receipt.get("archives", []):
                source = Path(archive["path"])
                name = source.relative_to(snapshot).as_posix()
                if source.resolve(strict=True) != source or files.get(name) != archive["sha256"]:
                    return None
                archive["path"] = name
            receipts.append([role, receipt])
        return json.dumps([recipe, plan, receipts], allow_nan=False)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def InitWorker(owner, reader):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import RepairReader

    global OPEN_DOCUMENT, QUALIFICATION
    OPEN_DOCUMENT, QUALIFICATION = RepairReader.ReplayImports(owner, reader)


def Compute(job):
    from RepairReader import Parameters, StageResult

    kind, identity, snapshot, data, key = job
    if kind == "parameters":
        path, digest = data
        raw = (snapshot / path).read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError(f"snapshot native file changed: {path}")
        value = Parameters(raw, identity[0], OPEN_DOCUMENT)
    else:
        value = StageResult(QUALIFICATION, {"output": snapshot}, identity, data)
    return kind, identity, key, value


def Jobs(snapshot, native, plans, files, owner_revision, cache, results):
    for identity, path in native.items():
        key = cache.Key("parameters", identity)
        value = cache.Get(key)
        if value is None:
            yield "parameters", identity, snapshot, (path, identity[1]), key
        else:
            results["parameters"][identity] = value
    for recipe, plan in plans.items():
        if plan is None:
            results["stages"][recipe] = {"status": "unavailable"}
            continue
        inputs = StageInputs(snapshot, recipe, plan, files)
        key = None if inputs is None else cache.Key("stages", [owner_revision, inputs])
        value = cache.Get(key)
        if value is None:
            yield "stages", recipe, snapshot, plan, key
        else:
            results["stages"][recipe] = value


def Run(owner, reader, snapshot, result, cache_path, secret, reader_revision, owner_revision, workers):
    import RepairReader

    if not 1 <= workers <= 3:
        raise ValueError("reader baseline requires one to three workers")
    VerifyPins(owner, reader, owner_revision, reader_revision)
    identity = [reader_revision, RuntimeIdentity(),
                FileHash(Path(__file__)), FileHash(Path(RepairReader.__file__))]
    cache = Cache(cache_path, secret, identity)
    try:
        files = RepairReader.Load(snapshot / "Files.json")
        native, roster = {}, {}
        for path, digest in files.items():
            if FileHash(snapshot / path) != digest:
                raise ValueError(f"snapshot native file changed: {path}")
            key = Path(path).suffix.lower(), digest
            roster[path] = key
            native.setdefault(key, path)

        InitWorker(owner, reader)
        plans = RepairReader.StagePlans(snapshot)
        results = {"parameters": {}, "stages": {}}
        jobs = Jobs(snapshot, native, plans, files, owner_revision, cache, results)
        if workers == 1:
            for kind, name, key, value in map(Compute, jobs):
                SaveResult(snapshot, results, cache, kind, name, key, value)
        else:
            with ProcessPoolExecutor(workers, initializer=InitWorker, initargs=(owner, reader)) as pool:
                for kind, name, key, value in pool.map(Compute, jobs, buffersize=2 * workers):
                    SaveResult(snapshot, results, cache, kind, name, key, value)
        VerifyPins(owner, reader, owner_revision, reader_revision)
        parameters = {path: results["parameters"][key] for path, key in roster.items()}
        RepairReader.WriteReplay(result, results["stages"], files, parameters)
        cache.Flush()
        checks = len(native) + sum(plan is not None for plan in plans.values())
        print(json.dumps({"hits": cache.hits, "checks": checks, "workers": workers}))
    finally:
        cache.Close()


def SaveResult(snapshot, results, cache, kind, name, key, value):
    results[kind][name] = value
    if "error" in value or value.get("status") == "crashed":
        return
    if kind == "stages":
        payload = Encode(value).lower()
        roots = (Encode(path)[1:-1].lower() for path in (str(snapshot), snapshot.as_posix()))
        if b'"crashed"' in payload or any(root in payload for root in roots):
            return
    cache.Put(key, value)


def Replay(owner, reader, snapshot, result, cache_path, secret, reader_revision, owner_revision):
    from RepairReader import Load
    from WindowsProcess import WindowsProcess
    from WindowsResources import host_resources

    resources = host_resources()
    physical = resources["available_memory_bytes"]
    if physical < 6 * GIB:
        raise MemoryError("free physical memory below 6 GiB")
    headroom = max(0, min(physical, resources["available_commit_bytes"]) - 6 * GIB)
    workers = min(3, resources["logical_cpus"], 1 + headroom // GIB)
    argv = [sys.executable, "-IB", __file__, *map(str, (owner, reader, snapshot, result, cache_path)),
            reader_revision, owner_revision, str(workers)]
    read_key, write_key = os.pipe()
    with os.fdopen(read_key, "rb") as credentials, TemporaryFile() as output:
        with os.fdopen(write_key, "wb") as channel:
            channel.write(secret)
        process = WindowsProcess(argv, reader, os.environ.copy(), output.fileno(), output.fileno(),
                                 stdin=credentials.fileno())
        try:
            status = process.wait(3600)
            process.finish()
        finally:
            process.close()
        output.seek(0)
        report = output.read().decode("utf-8", errors="replace")
        if status:
            raise ValueError("reader baseline replay failed:\n" + report)
    return Load(result), json.loads(report)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    owner, reader, snapshot, result, cache_path = map(Path, sys.argv[1:6])
    reader_revision, owner_revision, workers = sys.argv[6:]
    secret = sys.stdin.buffer.read(32)
    if len(secret) != 32:
        raise ValueError("reader baseline requires a dispatcher key")
    Run(owner, reader, snapshot, result, cache_path, secret, reader_revision, owner_revision, int(workers))
