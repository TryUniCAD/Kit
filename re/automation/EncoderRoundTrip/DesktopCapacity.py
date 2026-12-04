from collections import deque
from contextlib import contextmanager
import ctypes
from ctypes import wintypes
import json
import math
import os
from threading import Condition, Event, Thread
import time
import winreg

import pywintypes
import win32api
import win32process

from ApplicationWorkers.WindowsIdentity import GET_PROCESS_TIMES
from NativeAcceptance.Records import WriteJson
from WindowsApi import KERNEL, require_success
from WindowsCpuLoad import system_cpu_times, ticks


GIB = 1024**3
MEMORY_RESERVE = 2 * GIB
INITIAL_INSTANCE_BYTES = 2 * GIB
REPRESENTATIVE_WORK_SAMPLES = 3
OFFLINE_WORKER_BYTES = GIB // 2
CPU_RESERVE = 1
SAMPLE_SECONDS = 1
CPU_WINDOW_SECONDS = 8
LOW_MEMORY_TIMEOUT = 45


class PerformanceInfo(ctypes.Structure):
    _fields_ = [
        ("size", wintypes.DWORD),
        ("commit_total", ctypes.c_size_t),
        ("commit_limit", ctypes.c_size_t),
        ("commit_peak", ctypes.c_size_t),
        ("physical_total", ctypes.c_size_t),
        ("physical_available", ctypes.c_size_t),
        ("system_cache", ctypes.c_size_t),
        ("kernel_total", ctypes.c_size_t),
        ("kernel_paged", ctypes.c_size_t),
        ("kernel_nonpaged", ctypes.c_size_t),
        ("page_size", ctypes.c_size_t),
        ("handles", wintypes.DWORD),
        ("processes", wintypes.DWORD),
        ("threads", wintypes.DWORD),
    ]


KERNEL.K32GetPerformanceInfo.argtypes = [ctypes.POINTER(PerformanceInfo), wintypes.DWORD]
KERNEL.K32GetPerformanceInfo.restype = wintypes.BOOL


def memory_status():
    state = PerformanceInfo()
    state.size = ctypes.sizeof(state)
    require_success(KERNEL.K32GetPerformanceInfo(ctypes.byref(state), state.size))
    return {
        "total_physical_bytes": state.physical_total * state.page_size,
        "available_physical_bytes": state.physical_available * state.page_size,
        "commit_limit_bytes": state.commit_limit * state.page_size,
        "available_commit_bytes": max(0, state.commit_limit - state.commit_total) * state.page_size,
    }


def cpu_model():
    try:
        with winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0"
        ) as key:
            return winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
    except OSError:
        return None


def process_counters(process):
    creation, exit_time, kernel, user = (wintypes.FILETIME() for _ in range(4))
    arguments = [ctypes.byref(item) for item in (creation, exit_time, kernel, user)]
    if not GET_PROCESS_TIMES(process.handle, *arguments):
        return None
    cpu_seconds = (ticks(kernel) + ticks(user)) / 10**7
    try:
        memory = win32process.GetProcessMemoryInfo(process.handle)
    except pywintypes.error:
        return cpu_seconds, None, None, None, None
    return (
        cpu_seconds, memory["WorkingSetSize"], memory["PeakWorkingSetSize"],
        memory["PagefileUsage"], memory["PeakPagefileUsage"],
    )


class DesktopCapacity:
    def __init__(self, output, ceiling):
        if ceiling < 1:
            raise ValueError("capacity ceiling must be positive")
        self.output = output
        self.ceiling = ceiling
        self.logical_cpus = os.cpu_count()
        affinity, _ = win32process.GetProcessAffinityMask(win32api.GetCurrentProcess())
        self.allowed_cpus = max(1, min(self.logical_cpus or 1, affinity.bit_count()))
        self.processor_model = cpu_model()
        self.single_group = KERNEL.GetActiveProcessorGroupCount() == 1
        self.condition = Condition()
        self.stopped = Event()
        self.thread = Thread(target=self.monitor, daemon=True, name="desktop-utilization")
        self.error = None
        self.summary = {}
        self.admitted = 0
        self.processes = {}
        self.cpu_ticks = deque()
        self.completed_work_peaks = deque(maxlen=12)
        self.cpu_per_instance = 0.6
        self.instance_bytes = INITIAL_INSTANCE_BYTES
        self.instance_commit = INITIAL_INSTANCE_BYTES
        self.latest = None
        self.time_started = time.monotonic()
        self.cpu_samples = 0
        self.cpu_sum = 0.0
        self.cpu_peak = 0.0
        self.min_available = None
        self.min_commit = None
        self.max_tracked_rss = 0
        self.max_running = 0
        self.max_tracked_work = 0
        self.measured_cpu_seconds = {}
        self.samples = 0
        self.admission_limited_samples = {"cpu": 0, "memory": 0, "commit": 0, "ceiling": 0, "sharing_cooldown": 0}
        self.resume_at = 0.0
        self.restore_ceiling_at = 0.0
        self.sharing_violations = 0
        self.author_failures = 0
        self.author_resume_at = 0.0
        self.author_restore_at = 0.0
        self.author_ceiling = ceiling
        self.admission_limited_samples["author_cooldown"] = 0
        self.waiters = 0
        self.offline_decision_count = 0
        self.offline_decisions = deque(maxlen=32)

    def __enter__(self):
        self.stream = (self.output / "DesktopUtilization.jsonl").open("x", encoding="utf-8")
        try:
            self.sample()
            self.thread.start()
        except BaseException:
            self.stream.close()
            raise
        return self

    def __exit__(self, error_type, *_):
        self.stopped.set()
        with self.condition:
            self.condition.notify_all()
        self.thread.join()
        self.stream.close()
        self.summary = {
            "processor_model": self.processor_model,
            "installed_logical_cpus": self.logical_cpus,
            "affinity_logical_cpus": self.allowed_cpus,
            "physical_memory_bytes": self.latest["total_physical_bytes"],
            "available_physical_bytes_min": self.min_available,
            "available_commit_bytes_min": self.min_commit,
            "commit_limit_bytes": self.latest["commit_limit_bytes"],
            "estimated_instance_commit_bytes": self.instance_commit,
            "memory_reserve_bytes": MEMORY_RESERVE,
            "cpu_reserve_cores": CPU_RESERVE,
            "initial_instance_working_set_bytes": INITIAL_INSTANCE_BYTES,
            "representative_peak_samples": len(self.completed_work_peaks),
            "estimated_instance_working_set_bytes": self.instance_bytes,
            "sample_seconds": SAMPLE_SECONDS,
            "samples": self.samples,
            "worker_ceiling": self.ceiling,
            "max_admitted_instances": self.max_running,
            "max_tracked_work_instances": self.max_tracked_work,
            "measured_process_cpu_seconds": {k: round(v, 3) for k, v in self.measured_cpu_seconds.items()},
            "host_busy_cores_mean": self.cpu_sum / self.cpu_samples if self.cpu_samples else None,
            "host_busy_cores_peak": self.cpu_peak if self.cpu_samples else None,
            "tracked_working_set_bytes_peak": self.max_tracked_rss,
            "limits_while_waiting_samples": self.admission_limited_samples,
            "sharing_violations": self.sharing_violations,
            "author_infrastructure_failures": self.author_failures,
            "offline_worker_budget_bytes": OFFLINE_WORKER_BYTES,
            "offline_decision_count": self.offline_decision_count,
            "recent_offline_decisions": list(self.offline_decisions),
            "monitor_error": str(self.error) if self.error is not None else None,
        }
        WriteJson(self.output / "DesktopUtilization.json", self.summary)
        if self.error is not None and error_type is None:
            raise RuntimeError("desktop utilization sampling failed") from self.error

    def monitor(self):
        try:
            while not self.stopped.wait(SAMPLE_SECONDS):
                self.sample()
        except Exception as error:
            with self.condition:
                self.error = error
                self.condition.notify_all()

    def sample(self):
        with self.condition:
            memory = memory_status()
            now = time.monotonic()
            busy_cores = self.sample_cpu(now)
            rows = []
            running_work = 0
            work_cpu_now = 0.0
            for pid, state in self.processes.items():
                process, kind, peaks, previous = state
                values = process_counters(process)
                if values is None:
                    continue
                cpu_seconds, rss, observed_peak, commit, observed_commit_peak = values
                used = None
                if previous is not None:
                    used = max(0.0, (cpu_seconds - previous[1]) / (now - previous[0]))
                state[2] = (max(peaks[0], observed_peak or 0), max(peaks[1], observed_commit_peak or 0))
                state[3] = now, cpu_seconds
                rows.append({
                    "pid": pid, "kind": kind, "cpu_seconds": round(cpu_seconds, 4),
                    "working_set_bytes": rss, "peak_working_set_bytes": observed_peak,
                    "commit_bytes": commit, "peak_commit_bytes": observed_commit_peak,
                    "busy_cores": round(used, 3) if used is not None else None,
                })
                if kind == "work" and used is not None:
                    running_work += 1
                    work_cpu_now += used
            if running_work:
                observed = max(0.2, min(self.allowed_cpus, work_cpu_now / running_work * 1.15))
                self.cpu_per_instance = self.cpu_per_instance * 0.75 + observed * 0.25
            peaks = [state[2] for state in self.processes.values() if state[1] == "work"]
            known_peaks = [*self.completed_work_peaks, *peaks]
            measured_rss = int(max((peak[0] for peak in known_peaks), default=0) * 1.25)
            measured_commit = int(max((peak[1] for peak in known_peaks), default=0) * 1.25)
            if len(self.completed_work_peaks) >= REPRESENTATIVE_WORK_SAMPLES:
                self.instance_bytes = measured_rss
                self.instance_commit = measured_commit
            else:
                self.instance_bytes = max(INITIAL_INSTANCE_BYTES, measured_rss)
                self.instance_commit = max(INITIAL_INSTANCE_BYTES, measured_commit)
            resource = {
                "elapsed_seconds": round(now - self.time_started, 3), "host_busy_cores": busy_cores,
                **memory,
                "estimated_instance_working_set_bytes": self.instance_bytes,
                "estimated_instance_commit_bytes": self.instance_commit,
                "estimated_instance_cores": round(self.cpu_per_instance, 3),
                "admitted_work": self.admitted, "waiting_work": self.waiters, "owned_processes": rows,
                "effective_worker_ceiling": self.effective_ceiling(now),
                "sharing_cooldown_remaining_seconds": round(max(0.0, self.resume_at - now), 3),
                "author_cooldown_remaining_seconds": round(max(0.0, self.author_resume_at - now), 3),
            }
            self.latest = resource
            limitation = self.limit() if self.waiters else None
            if limitation is not None:
                self.admission_limited_samples[limitation] += 1
            self.samples += 1
            available = memory["available_physical_bytes"]
            self.min_available = available if self.min_available is None else min(available, self.min_available)
            commit_available = memory["available_commit_bytes"]
            self.min_commit = commit_available if self.min_commit is None else min(commit_available, self.min_commit)
            self.max_tracked_rss = max(self.max_tracked_rss, sum(row["working_set_bytes"] or 0 for row in rows))
            if busy_cores is not None:
                self.cpu_samples += 1
                self.cpu_sum += busy_cores
                self.cpu_peak = max(self.cpu_peak, busy_cores)
            self.stream.write(json.dumps(resource, separators=(",", ":")) + "\n")
            self.stream.flush()
            self.condition.notify_all()

    def sample_cpu(self, now):
        if not self.single_group:
            return None
        idle, total = system_cpu_times()
        self.cpu_ticks.append((now, idle, total))
        while len(self.cpu_ticks) > 2 and now - self.cpu_ticks[1][0] >= CPU_WINDOW_SECONDS:
            self.cpu_ticks.popleft()
        then, first_idle, first_total = self.cpu_ticks[0]
        if now - then < SAMPLE_SECONDS / 2 or not 0 <= idle - first_idle <= total - first_total:
            return None
        if total == first_total:
            return None
        fraction = 1 - (idle - first_idle) / (total - first_total)
        return round(fraction * (self.logical_cpus or self.allowed_cpus), 3)

    def effective_ceiling(self, now):
        sharing_ceiling = max(1, self.ceiling - int(now < self.restore_ceiling_at))
        return min(sharing_ceiling, self.author_ceiling) if now < self.author_restore_at else sharing_ceiling

    def sharing_violation(self, attempt):
        delay = min(8, 2 ** (attempt + 1))
        with self.condition:
            now = time.monotonic()
            self.sharing_violations += 1
            self.resume_at = max(self.resume_at, now + delay)
            self.restore_ceiling_at = max(self.restore_ceiling_at, now + 15)
            self.condition.notify_all()
        return delay

    def author_failure(self, attempt):
        delay = min(8, 3 * (attempt + 1))
        with self.condition:
            now = time.monotonic()
            self.author_failures += 1
            ceiling = max(1, min(self.ceiling - 1, self.admitted - 1))
            self.author_ceiling = min(self.effective_ceiling(now), ceiling)
            self.author_resume_at = max(self.author_resume_at, now + delay)
            self.author_restore_at = max(self.author_restore_at, now + 15)
            self.condition.notify_all()
        return delay

    def pending_work(self):
        work = [
            row for row in self.latest["owned_processes"]
            if row["kind"] == "work" and row["pid"] in self.processes
        ] if self.latest is not None else []
        pending = max(0, self.admitted - len(work))
        reserved = pending * self.instance_bytes + sum(
            max(0, self.instance_bytes - (row["working_set_bytes"] or 0)) for row in work
        )
        commit = pending * self.instance_commit + sum(
            max(0, self.instance_commit - (row["commit_bytes"] or 0)) for row in work
        )
        return pending, reserved, commit

    def offline_width(self, ready_count, ceiling=None):
        if ready_count < 0 or ceiling is not None and ceiling < 1:
            raise ValueError("offline worker planning requires a nonnegative task count and positive ceiling")
        if not ready_count:
            return 0
        with self.condition:
            snapshot = self.latest or memory_status()
            available = snapshot["available_physical_bytes"]
            commit_available = snapshot["available_commit_bytes"]
            busy = snapshot.get("host_busy_cores")
            pending, reserved, reserved_commit = self.pending_work()
            usable_cores = max(1, self.allowed_cpus - CPU_RESERVE)
            if busy is None:
                cpu_slots = min(2, usable_cores)
            else:
                cpu_slots = max(1, math.floor(usable_cores - busy - pending * self.cpu_per_instance))
            memory_slots = max(1, min(
                available - MEMORY_RESERVE - reserved, commit_available - MEMORY_RESERVE - reserved_commit
            ) // OFFLINE_WORKER_BYTES)
            width = min(ready_count, ready_count if ceiling is None else ceiling, cpu_slots, memory_slots)
            self.offline_decision_count += 1
            self.offline_decisions.append({
                "elapsed_seconds": round(time.monotonic() - self.time_started, 3),
                "ready": ready_count, "ceiling": ceiling, "selected_workers": width,
                "available_physical_bytes": available, "host_busy_cores": busy,
                "cpu_slots": cpu_slots, "memory_slots": memory_slots, "reserved_native_bytes": reserved,
                "available_commit_bytes": commit_available, "reserved_native_commit_bytes": reserved_commit,
            })
            return width

    def limit(self, memory=None):
        now = time.monotonic()
        if now < self.author_resume_at:
            return "author_cooldown"
        if now < self.resume_at:
            return "sharing_cooldown"
        if self.admitted >= self.effective_ceiling(now):
            return "ceiling"
        pending, reserved, reserved_commit = self.pending_work()
        memory = self.latest if memory is None else memory
        if memory["available_physical_bytes"] < MEMORY_RESERVE + self.instance_bytes + reserved:
            return "memory"
        if memory["available_commit_bytes"] < MEMORY_RESERVE + self.instance_commit + reserved_commit:
            return "commit"
        usable_cores = max(1, self.allowed_cpus - CPU_RESERVE)
        busy = self.latest["host_busy_cores"]
        if busy is None:
            busy = 0 if self.single_group else self.cpu_per_instance * (self.admitted - pending)
        if self.admitted and busy + (pending + 1) * self.cpu_per_instance > usable_cores:
            return "cpu"
        return None

    @contextmanager
    def admit(self, launch=None):
        with self.condition:
            self.waiters += 1
            low_memory_since = None
            try:
                while True:
                    if self.error is not None or self.stopped.is_set():
                        raise RuntimeError("desktop utilization monitor is unavailable") from self.error
                    limit = self.limit(memory_status() if launch is not None else None)
                    wait_for = SAMPLE_SECONDS
                    if limit is None:
                        launched, delay = launch() if launch is not None else (None, 0)
                        if not delay:
                            self.admitted += 1
                            self.max_running = max(self.max_running, self.admitted)
                            break
                        wait_for = min(delay, SAMPLE_SECONDS)
                    if limit in ("memory", "commit") and not self.admitted:
                        now = time.monotonic()
                        low_memory_since = now if low_memory_since is None else low_memory_since
                        if now - low_memory_since >= LOW_MEMORY_TIMEOUT:
                            raise RuntimeError("physical memory or Windows commit headroom remained below the desktop launch reserve for 45 seconds")
                    else:
                        low_memory_since = None
                    self.condition.wait(timeout=wait_for)
            finally:
                self.waiters -= 1
        try:
            yield launched
        finally:
            with self.condition:
                self.admitted -= 1
                self.condition.notify_all()

    def track(self, process, kind):
        with self.condition:
            self.processes[process.pid] = [process, kind, (0, 0), None]
            self.max_tracked_work = max(self.max_tracked_work, sum(s[1] == "work" for s in self.processes.values()))

    def untrack(self, process, *, representative=True):
        with self.condition:
            state = self.processes.pop(process.pid, None)
            if state is not None:
                _, kind, peaks, previous = state
                values = process_counters(process)
                if values is not None or previous is not None:
                    cpu_seconds = values[0] if values is not None else previous[1]
                    self.measured_cpu_seconds[kind] = self.measured_cpu_seconds.get(kind, 0.0) + cpu_seconds
                if values is not None:
                    peaks = (max(peaks[0], values[2] or 0), max(peaks[1], values[4] or 0))
                if kind == "work" and representative and all(peaks):
                    self.completed_work_peaks.append(peaks)
