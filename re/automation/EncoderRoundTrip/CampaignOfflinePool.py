from concurrent.futures import Future, ProcessPoolExecutor, TimeoutError
from concurrent.futures.process import BrokenProcessPool
from contextlib import contextmanager
from multiprocessing import get_context
from os import getpid
from pathlib import Path
from threading import RLock, Timer
from time import perf_counter

from EncoderRoundTrip.Artifacts import DOCUMENT_LIMIT, NATIVE_LIMIT, digest
from EncoderRoundTrip.Pipeline import APPLICATIONS, _checkout_identity
from NativeAcceptance.Records import ReadBytes


_ADAPTER = APPLICATIONS["solidworks"][2]
_writer = None
_replay_checkout = None
_replay_import_seconds = None


def _start_writer(root, source, snapshot):
    global _writer
    began = perf_counter()
    from EncoderRoundTrip.Pipeline import CampaignWriterSource

    _writer = CampaignWriterSource(root, source, snapshot)
    _writer.start_seconds = perf_counter() - began


def _write_trial(root, source, output, depth, snapshot):
    from EncoderRoundTrip.DesktopPreparation import generate_candidate

    result = generate_candidate(root, source, output, depth, snapshot, campaign_source=_writer)
    result["offline_worker"] = {
        "pid": getpid(), "start_seconds": _writer.start_seconds,
        "checkout_seconds": _writer.checkout_seconds, "restore_seconds": _writer.restore_seconds,
    }
    return result


def _start_replay(root, checkout):
    global _replay_checkout, _replay_import_seconds
    began = perf_counter()
    from EncoderRoundTrip.Receipts import validate_attachment_pair

    if not callable(validate_attachment_pair) or _checkout_identity(root, _ADAPTER) != checkout:
        raise ValueError("receipt worker started against a different campaign SDK epoch")
    _replay_checkout = checkout
    _replay_import_seconds = perf_counter() - began


def _replay_trial(trial):
    from EncoderRoundTrip.DesktopReceipts import receipt_record

    began = perf_counter()
    record = receipt_record(trial, checkout=_replay_checkout)
    return {
        **record, "pid": getpid(), "start_seconds": _replay_import_seconds,
        "seconds": perf_counter() - began,
    }


class CampaignOfflinePool:
    def __init__(self, root, source, writer_snapshot, *, writer_workers, replay_workers):
        self.root = Path(root).resolve(strict=True)
        self.source = Path(source).resolve(strict=True)
        self.snapshot = {**writer_snapshot, "checkout": dict(writer_snapshot["checkout"])}
        self.writer_workers = writer_workers
        self.replay_workers = replay_workers
        if not (1 <= writer_workers <= 32 and 1 <= replay_workers <= 32):
            raise ValueError("offline worker pool widths must be between 1 and 32")
        self._lock = RLock()
        self._writer_pool = self._replay_pool = None
        self._active = False
        self._entered = False
        self._failed = False
        self._stats = {
            "epoch_checks": 0, "epoch_seconds": 0.0, "writer_trials": 0,
            "replay_trials": 0, "replay_seconds": 0.0, "replay_wait_seconds": 0.0,
            "writer_processes": {}, "replay_processes": {},
        }

    def __enter__(self):
        with self._lock:
            if self._entered:
                raise RuntimeError("offline pool cannot be entered twice")
            self._entered = self._active = True
            try:
                self.check_epoch()
            except BaseException:
                self._active = False
                raise
        return self

    def _require_active(self):
        if not self._active or self._failed:
            raise RuntimeError("offline campaign epoch is closed or invalid")

    def _check_inputs(self):
        try:
            if (
                digest(ReadBytes(self.source, NATIVE_LIMIT)) != self.snapshot["source_sha256"]
                or digest(ReadBytes(self.snapshot["path"], DOCUMENT_LIMIT)) != self.snapshot["neutral_sha256"]
            ):
                raise ValueError("offline campaign source or neutral document changed")
        except BaseException:
            self._failed = True
            raise

    def check_epoch(self):
        with self._lock:
            self._require_active()
            began = perf_counter()
            try:
                self._check_inputs()
                if _checkout_identity(self.root, _ADAPTER) != self.snapshot["checkout"]:
                    raise ValueError("offline campaign SDK epoch changed")
            except BaseException:
                self._failed = True
                raise
            finally:
                self._stats["epoch_checks"] += 1
                self._stats["epoch_seconds"] += perf_counter() - began

    def _submit(self, executor, target, *args):
        try:
            return executor.submit(target, *args)
        except BrokenProcessPool:
            self._failed = True
            raise

    def submit_writer(self, root, source, output, depth):
        with self._lock:
            self._require_active()
            if Path(root).resolve() != self.root or Path(source).resolve() != self.source:
                raise ValueError("offline writer request belongs to a different campaign")
            if self._writer_pool is None:
                self._writer_pool = ProcessPoolExecutor(
                    max_workers=self.writer_workers, mp_context=get_context("spawn"),
                    initializer=_start_writer, initargs=(self.root, self.source, self.snapshot),
                )
            executor = self._writer_pool
            future = self._submit(executor, _write_trial, self.root, self.source, output, depth, self.snapshot)
        if hasattr(executor, "kill_workers"):
            deadline = Timer(300, self._writer_deadline, args=(executor, future))
            deadline.daemon = True
            deadline.start()
            future.add_done_callback(lambda completed: deadline.cancel())
        result = Future()
        result.add_done_callback(lambda completed: future.cancel() if completed.cancelled() else None)
        future.add_done_callback(lambda worker: self._finish_writer(worker, result))
        return result

    def _writer_deadline(self, executor, future):
        with self._lock:
            if self._active and not future.done() and not self._stats.get("writer_deadline_exceeded"):
                self._failed = True
                self._stats["writer_deadline_exceeded"] = True
                executor.kill_workers()

    def _finish_writer(self, worker, result):
        if worker.cancelled():
            result.cancel()
            return
        if not result.set_running_or_notify_cancel():
            return
        failure = worker.exception()
        if failure is not None:
            if isinstance(failure, BrokenProcessPool):
                with self._lock:
                    self._failed = True
            result.set_exception(failure)
            return
        manifest = worker.result()
        record = manifest["offline_worker"]
        with self._lock:
            self._stats["writer_trials"] += 1
            self._stats["writer_processes"][record["pid"]] = record
        result.set_result(manifest)

    def replay(self, trial):
        began = perf_counter()
        with self._lock:
            self._require_active()
            if self._replay_pool is None:
                self._replay_pool = ProcessPoolExecutor(
                    max_workers=self.replay_workers, mp_context=get_context("spawn"),
                    initializer=_start_replay, initargs=(self.root, self.snapshot["checkout"]),
                )
            executor = self._replay_pool
            if not hasattr(executor, "kill_workers"):
                return None
            future = self._submit(executor, _replay_trial, trial)
        try:
            record = future.result(timeout=120)
        except (BrokenProcessPool, TimeoutError) as error:
            with self._lock:
                self._failed = True
                if isinstance(error, TimeoutError) and not self._stats.get("replay_deadline_exceeded"):
                    self._stats["replay_deadline_exceeded"] = True
                    executor.kill_workers()
            raise
        with self._lock:
            self._stats["replay_trials"] += 1
            self._stats["replay_seconds"] += record["seconds"]
            self._stats["replay_wait_seconds"] += perf_counter() - began
            self._stats["replay_processes"][record["pid"]] = {"start_seconds": record["start_seconds"]}
        return record

    @contextmanager
    def publication_guard(self):
        with self._lock:
            self._require_active()
            self._check_inputs()
            yield

    def telemetry(self):
        with self._lock:
            return {
                **self._stats,
                "writer_processes": dict(self._stats["writer_processes"]),
                "replay_processes": dict(self._stats["replay_processes"]),
            }

    def __exit__(self, error_type, *_):
        with self._lock:
            self._active = False
        for worker in (self._writer_pool, self._replay_pool):
            if worker is None:
                continue
            if error_type is not None and hasattr(worker, "kill_workers"):
                worker.kill_workers()
            worker.shutdown(wait=True, cancel_futures=True)
