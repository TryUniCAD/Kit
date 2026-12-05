"""Measure a saved blind-boss edit while its editor and independent verifier coexist."""

import argparse
from contextlib import ExitStack
from hashlib import sha256
import math
from pathlib import Path
import secrets
import stat
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[4]
sys.path[:0] = [str(ROOT / "re/automation"), str(ROOT / "re/tooling/sw2026")]

from ApplicationWorkers.SolidWorksAvailability import HoldMutex, IsSolidWorksRunning, OracleMutex
from EncoderRoundTrip.DesktopSession import executable, stop_owned
from NativeAcceptance.CompareDocument import SameValues
from NativeAcceptance.Records import ReadBytes, ReadJson, WriteJson
from NativeAcceptance.SolidWorksCom import Member
from NativeAcceptance.SolidWorksMeasure import MeasurePart

SOURCE = "re/solidworks/measurements/2026/AutomationSemantics/Acceptance703/Writer/reconstruction.SLDPRT"
SOURCE_HASH = "483d819c9b42b8d261a3510745f28a7a2bda3bda90230061df4200996372b773"
DIMENSION = "D1@Boss-Extrude1"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def identify(app, doc, expected):
    actual = Path(Member(doc, "GetPathName")).resolve()
    need(actual == expected.resolve(), "SOLIDWORKS returned a different document path")
    need(int(Member(app, "GetDocumentCount")) == 1, "owned process must retain exactly one document")


class NativeOpenRefused(ValueError):
    def __init__(self, errors, warnings, returned_document):
        self.open_errors = errors
        self.open_warnings = warnings
        self.returned_document = returned_document
        super().__init__(f"read-only OpenDoc6 refused, errors={errors}, warnings={warnings}")


def open_part(app, path):
    import pythoncom
    from win32com.client import VARIANT

    error = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    warning = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
    doc = app.OpenDoc6(str(path), 1, 3, "", error, warning)
    if doc is None or error.value or warning.value & ~2:
        raise NativeOpenRefused(int(error.value), int(warning.value), doc is not None)
    identify(app, doc, path)
    need(bool(Member(doc, "IsOpenedReadOnly")), "SOLIDWORKS did not open the document read-only")
    return doc, dict(open_options=3, open_errors=int(error.value), open_warnings=int(warning.value))


def measurement(app, doc, path):
    identify(app, doc, path)
    need(doc.ForceRebuild3(False), "native rebuild failed")
    out = MeasurePart(doc, app)
    need(
        len(out["bodies"]) == 1 and not any(feature["health"] for feature in out["features"]),
        "expected a single healthy solid",
    )
    return out


def snapshot(path, capture=None):
    try:
        return ReadBytes(path)
    except OSError as error:
        # A writer can legitimately block the exclusive-read-sharing check while it retains the file.
        if getattr(error, "winerror", None) not in (32, 33):
            raise
        before_stat = path.lstat()
        if capture is not None:
            capture.append(getattr(error, "winerror"))
        need(
            stat.S_ISREG(before_stat.st_mode)
            and before_stat.st_size <= 16 * 1024 * 1024
            and before_stat.st_nlink == 1
            and not getattr(before_stat, "st_file_attributes", 0) & 0x400,
            "saved snapshot must be a bounded regular file",
        )
        before = path.read_bytes()
        after = path.read_bytes()
        final = path.stat()
        need(
            (before_stat.st_ino, before_stat.st_mtime_ns, before_stat.st_size)
            == (final.st_ino, final.st_mtime_ns, final.st_size)
            and before == after
            and len(before) == before_stat.st_size,
            "live saved bytes changed during the copy",
        )
        return before


def run_worker(folder, pid):
    import pythoncom
    from EncoderRoundTrip.DesktopWorker import attach
    from win32com.client import VARIANT

    req = ReadJson(folder / "Request.json")
    app = attach(pid)
    app.UserControlBackground = True
    app.Visible = False
    source = folder / req["source"]
    if req.get("shared_editor_path"):
        need(
            req["role"] in ("live", "fresh") and req["source"] == "Edited.SLDPRT",
            "shared path is restricted to the saved editor document for the current attempt",
        )
        source = folder.parent / "Editor" / "Edited.SLDPRT"
    initial_hash = sha256(snapshot(source)).hexdigest()
    need(initial_hash == req["sha256"], "native input differs from requested bytes")
    document, native_open = open_part(app, source)
    record = dict(
        pid=pid,
        nonce=req["nonce"],
        role=req["role"],
        ready=time.time(),
        build=str(Member(app, "RevisionNumber")),
        source_sha256=initial_hash,
        documents_at_ready=1,
    )
    if req["role"] == "editor":
        baseline = measurement(app, document, source)
        parameters = [
            item for item in baseline["parameters"] if item["name"] == DIMENSION and item["driving"]
        ]
        need(
            len(parameters) == 1 and parameters[0]["unit"] == "m",
            "source lacks the expected editable boss dimension",
        )
        param = document.Parameter(DIMENSION)
        original = float(param.SystemValue)
        edited = original * 1.1
        param.SystemValue = edited
        need(
            math.isclose(float(param.SystemValue), edited, rel_tol=1e-10),
            "native dimension edit did not stick",
        )
        saved_measurement = measurement(app, document, source)
        need(
            not SameValues(baseline["bodies"], saved_measurement["bodies"]),
            "driving edit did not change geometry",
        )
        saved = folder / "Edited.SLDPRT"
        error = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
        warning = VARIANT(pythoncom.VT_BYREF | pythoncom.VT_I4, 0)
        export = VARIANT(pythoncom.VT_DISPATCH, None)
        need(
            document.Extension.SaveAs(str(saved), 0, 1, export, error, warning)
            and not error.value
            and not warning.value,
            f"native SaveAs failed, errors={error.value}, warnings={warning.value}",
        )
        identify(app, document, saved)
        record.update(
            saved_sha256=sha256(snapshot(saved)).hexdigest(),
            saved="Edited.SLDPRT",
            native=saved_measurement,
            baseline=baseline,
            original_value=original,
            edited_value=edited,
        )
        current_path = saved
    else:
        record["native"] = measurement(app, document, source)
        current_path = source
        need(sha256(snapshot(source)).hexdigest() == req["sha256"], "reopen changed snapshot input bytes")
    record.update(
        ready=time.time(),
        open_name=current_path.name,
        shared_editor_path=req.get("shared_editor_path", False),
        **native_open,
        open_read_only=bool(Member(document, "IsOpenedReadOnly")),
    )
    WriteJson(folder / "Ready.json", record)
    command = sys.stdin.buffer.read(1)
    if command == b"m":
        second = measurement(app, document, current_path)
        WriteJson(
            folder / "Remeasure.json",
            dict(
                pid=pid,
                nonce=req["nonce"],
                observed=time.time(),
                native=second,
                sha256=sha256(snapshot(current_path)).hexdigest(),
                documents=1,
            ),
        )
        command = sys.stdin.buffer.read(1)
    need(command in (b"", b"x"), "unexpected worker control byte")


def worker_error(error):
    record = dict(
        type=type(error).__name__,
        detail=str(error),
        winerror=getattr(error, "winerror", None),
        hresult=getattr(error, "hresult", None),
        when=time.time(),
    )
    if isinstance(error, NativeOpenRefused):
        record.update(
            open_options=3,
            open_errors=error.open_errors,
            open_warnings=error.open_warnings,
            open_returned_document=error.returned_document,
            read_only_open_refused=True,
        )
    return record


class Owner:
    def __init__(self, path, exe, role, content, attempt, deadline, *, shared_editor_path=False):
        from EncoderRoundTrip.DesktopProcess import DesktopProcess

        self.path = path
        self.deadline = deadline
        self.cad = None
        self.worker = None
        source = "Edited.SLDPRT" if shared_editor_path else f"{role}.SLDPRT"
        self.req = dict(
            nonce=secrets.token_hex(24),
            role=role,
            source=source,
            sha256=sha256(content).hexdigest(),
            shared_editor_path=shared_editor_path,
        )
        path.mkdir()
        if not shared_editor_path:
            (path / source).write_bytes(content)
        WriteJson(path / "Request.json", self.req)
        self.life = dict(operation=role, started=time.time(), attempt=attempt, nonce=self.req["nonce"])
        try:
            self.cad = DesktopProcess([str(exe)], exe.parent, allow_descendants=True)
            self.life["pid"] = self.cad.pid
            with (path / "Worker.log").open("xb") as log:
                self.worker = DesktopProcess(
                    [
                        sys.executable,
                        "-B",
                        str(Path(__file__).resolve()),
                        "--worker",
                        str(path),
                        str(self.cad.pid),
                    ],
                    Path.cwd(),
                    stdout=log,
                    hold_stdin=True,
                )
            self.ready = self.wait("Ready.json")
        except BaseException:
            self.stop()
            raise

    def wait(self, name):
        until = time.monotonic() + self.deadline
        target = self.path / name
        while time.monotonic() < until:
            if target.is_file():
                value = ReadJson(target)
                need(
                    value.get("pid") == self.cad.pid and value.get("nonce") == self.req["nonce"],
                    "native handoff record identity differs from owned process",
                )
                self.assert_live()
                return value
            self.assert_live()
            time.sleep(0.10)
        self.life["timed_out"] = True
        raise TimeoutError(f"{self.req['role']} did not write {name}")

    def assert_live(self):
        if self.cad.poll() is not None or self.worker.poll() is not None:
            failure = self.path / "Failure.json"
            evidence = ReadJson(failure) if failure.is_file() else {}
            raise RuntimeError(f"owned {self.req['role']} process or worker exited: {evidence}")

    def remeasure(self):
        self.assert_live()
        self.worker.stdin.write(b"m")
        self.worker.stdin.flush()
        return self.wait("Remeasure.json")

    def stop(self):
        try:
            if self.cad is not None:
                cad, self.cad = self.cad, None
                stop_owned(cad, self.path, self.life)
        finally:
            if self.worker is not None:
                worker, self.worker = self.worker, None
                try:
                    worker.stdin.close()
                    try:
                        self.life["worker_exit_code"] = worker.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        self.life["worker_timed_out"] = True
                        if worker.kill():
                            self.life["worker_forced_stop"] = True
                        self.life["worker_exit_code"] = worker.wait(timeout=15)
                finally:
                    worker.close()
                    WriteJson(self.path / "Lifetime.json", self.life)


def verify(reference, observed, phase):
    for field in ("bodies", "features", "parameters", "sketches", "semantics", "configuration"):
        need(
            field in observed and SameValues(reference[field], observed[field]),
            f"{phase} changed native {field}",
        )


def try_handoff(folder, exe, source, attempt, offset, deadline, same_path=False):
    started = time.monotonic()
    parent_snapshot_lock_errors = []
    with ExitStack() as owners:
        editor = Owner(folder / "Editor", exe, "editor", source, attempt, deadline)
        owners.callback(editor.stop)
        saved = editor.path / editor.ready["saved"]
        immutable = snapshot(saved, parent_snapshot_lock_errors)
        expected = editor.ready["saved_sha256"]
        need(
            sha256(immutable).hexdigest() == expected, "live editor saved bytes changed after acknowledgement"
        )
        delay = offset - (time.time() - editor.life["started"])
        if delay > 0:
            time.sleep(delay)
        verifier = Owner(
            folder / "LiveVerifier", exe, "live", immutable, attempt, deadline, shared_editor_path=same_path
        )
        owners.callback(verifier.stop)
        editor.assert_live()
        verifier.assert_live()
        need(
            editor.cad.pid != verifier.cad.pid
            and editor.ready["build"] == verifier.ready["build"]
            and verifier.ready["source_sha256"] == expected,
            "live verifier identity, build or source differs",
        )
        verify(editor.ready["native"], verifier.ready["native"], "live reopened snapshot")
        concurrent_observed = time.time()
        need(
            sha256(snapshot(saved, parent_snapshot_lock_errors)).hexdigest() == expected,
            "original saved bytes changed during concurrent reopen",
        )
        editor.stop()
        need(editor.life.get("forced_stop") is True, "editor did not remain live until deliberate force stop")
        verifier.assert_live()
        second = verifier.remeasure()
        need(
            second["sha256"] == expected
            and second["documents"] == 1
            and second["observed"] >= editor.life["ended"],
            "live verifier no longer holds the expected saved snapshot",
        )
        verify(editor.ready["native"], second["native"], "post-editor-stop live verifier")
        verifier.stop()
        need(
            verifier.life.get("forced_stop") is True,
            "live verifier did not remain live until deliberate force stop",
        )
        fresh = Owner(
            folder / "FreshVerifier", exe, "fresh", immutable, attempt, deadline, shared_editor_path=same_path
        )
        owners.callback(fresh.stop)
        need(
            fresh.cad.pid not in {editor.life["pid"], verifier.life["pid"]}
            and fresh.life["started"] >= max(editor.life["ended"], verifier.life["ended"])
            and fresh.ready["source_sha256"] == expected
            and fresh.ready["build"] == editor.ready["build"],
            "fresh verifier does not independently bind the same saved bytes and native build",
        )
        verify(editor.ready["native"], fresh.ready["native"], "fresh reopened snapshot")
        fresh.stop()
        need(
            fresh.life.get("forced_stop") is True,
            "fresh verifier did not remain live until deliberate force stop",
        )
        final_paths = (
            (saved,)
            if same_path
            else (saved, verifier.path / verifier.req["source"], fresh.path / fresh.req["source"])
        )
        for path in final_paths:
            need(
                sha256(snapshot(path)).hexdigest() == expected,
                "saved snapshot changed between observation and final process exit",
            )
    return dict(
        status="passed",
        attempt=attempt,
        mode="same_path" if same_path else "immutable_copy",
        source_sha256=SOURCE_HASH,
        saved_sha256=expected,
        live_native_open={
            key: verifier.ready[key]
            for key in ("open_options", "open_errors", "open_warnings", "open_read_only")
        },
        direct_open_refused=False if same_path else None,
        editor=editor.life,
        live_verifier=verifier.life,
        fresh_verifier=fresh.life,
        overlapped_observation=concurrent_observed,
        post_editor_stop_observation=second["observed"],
        simultaneous_lifetime_seconds=editor.life["ended"] - verifier.life["started"],
        wall_seconds=time.monotonic() - started,
        original_dimension=editor.ready["original_value"],
        edited_dimension=editor.ready["edited_value"],
        dimension=DIMENSION,
        application_build=editor.ready["build"],
        shared_read_fallback_winerrors=parent_snapshot_lock_errors,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--attempts", type=int, default=3, choices=range(1, 4))
    parser.add_argument(
        "--same-path",
        action="store_true",
        help="attempt a read-only open of the exact document path still held by the editor",
    )
    parser.add_argument("--launch-offset", type=float, default=6.0)
    parser.add_argument("--deadline", type=float, default=180.0)
    args = parser.parse_args()
    if sys.platform != "win32":
        parser.error("this research probe requires a licensed SOLIDWORKS desktop on Windows")
    if not 0 <= args.launch_offset <= 60 or not 5 <= args.deadline <= 300:
        parser.error("invalid launch offset or native deadline")
    path = args.output.resolve()
    try:
        if path.exists():
            raise ValueError("use an unused output directory")
        revision = subprocess.check_output(
            ["git", "--no-replace-objects", "rev-parse", "HEAD"], cwd=ROOT, timeout=30, text=True
        ).strip()
        data = subprocess.check_output(
            ["git", "--no-replace-objects", "show", f"{revision}:{SOURCE}"], cwd=ROOT, timeout=30
        )
        need(sha256(data).hexdigest() == SOURCE_HASH, "pinned source hash differs")
        return run_probe(args, path, data, revision)
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as error:
        print(f"live handoff: {error}", file=sys.stderr)
        return 2


def run_probe(args, path, data, revision):
    mode = "same_path" if args.same_path else "immutable_copy"
    metadata = dict(
        mode=mode,
        source_revision=revision,
        source_sha256=SOURCE_HASH,
        script_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
        launch_offset_seconds=args.launch_offset,
        deadline_seconds=args.deadline,
    )
    failure = []
    with HoldMutex(OracleMutex) as held:
        need(held and not IsSolidWorksRunning(), "native desktop oracle is unavailable")
        exe = executable()
        path.mkdir(parents=True, exist_ok=False)
        for index in range(1, args.attempts + 1):
            attempt = path / f"Attempt{index:02}"
            attempt.mkdir()
            try:
                result = try_handoff(
                    attempt, exe, data, index, args.launch_offset, args.deadline, args.same_path
                )
                WriteJson(path / "Summary.json", {**metadata, **result, "failed_attempts": failure})
                print("live handoff and independent reopen passed", flush=True)
                return 0
            except Exception as error:
                record = worker_error(error)
                native_failure = attempt / "LiveVerifier" / "Failure.json"
                if native_failure.is_file():
                    record["live_native_error"] = ReadJson(native_failure)
                failure.append(dict(attempt=index, **record))
                WriteJson(attempt / "AttemptFailure.json", record)
                if IsSolidWorksRunning():
                    break
        refused = any(a.get("live_native_error", {}).get("read_only_open_refused", False) for a in failure)
        WriteJson(
            path / "Summary.json",
            {
                **metadata,
                "status": "failed",
                "direct_open_refused": refused if args.same_path else None,
                "failed_attempts": failure,
            },
        )
    print("live handoff did not complete; inspect Summary.json in the output directory", file=sys.stderr)
    return 3


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--worker":
        folder = Path(sys.argv[2])
        try:
            run_worker(folder, int(sys.argv[3]))
        except BaseException as error:
            WriteJson(folder / "Failure.json", worker_error(error))
            raise
    else:
        sys.exit(main())
