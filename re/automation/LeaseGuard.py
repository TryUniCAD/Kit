# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

import math
import subprocess
import threading
import time

from Processes import KILL_SIGNAL, finish_process, signal_group
from RecoveryFence import StaleOwner


# a blocked claim or settlement must never prevent an active worker from renewing its lease
class LeaseGuard:
    def __init__(self, session):
        self.session = session
        self.done = threading.Event()
        self.error = None
        self.lock = threading.RLock()
        self.thread = threading.Thread(target=self.monitor, name="lease-guard", daemon=True)
        self.margin = min(session.renew_every / 2, 1.0)
        self.confirm(session.lease_until)

    def confirm(self, expiry):
        remaining = min(expiry, self.session.deadline) - time.time()
        if not math.isfinite(remaining) or remaining <= self.margin:
            raise ValueError("insufficient confirmed lease for runner")
        self.session.lease_until = expiry
        self.cutoff = time.monotonic() + remaining - self.margin

    def remaining(self):
        wall = min(self.session.lease_until, self.session.deadline) - time.time()
        return min(wall - self.margin, self.cutoff - time.monotonic())

    def start(self):
        self.thread.start()

    def cancel(self):
        with self.lock:
            self.done.set()
        if self.thread.ident is not None:
            self.thread.join()

    # reaping and signalling are mutually exclusive so the guard cannot target a recycled process id
    def reap(self):
        with self.lock:
            result = finish_process(self.session.process)
            if result is not None:
                self.done.set()
        if result is not None:
            self.thread.join()
            if self.error is not None:
                self.session.supervisor.report("renew_error", self.session, {"error": self.error})
        return result

    # an unexpected supervisor exit must not leave the observer renewing an orphan
    def abort(self):
        try:
            self.expire()
        finally:
            self.cancel()
        if self.session.process.returncode is None:
            self.session.process.wait(timeout=5)

    def expire(self):
        with self.lock:
            if self.done.is_set():
                return
            session = self.session
            session.kill_at = time.time()
            if session.stop_reason is None:
                session.stop_reason = "stale_lease"
            session.killed = signal_group(session.pid, KILL_SIGNAL)

    def renew(self, timeout):
        session = self.session
        grouped = hasattr(session, "members")
        adapter = session.supervisor.adapter
        request = adapter.RenewGroup if grouped else adapter.RenewLease
        reply = request(session.claim_path, timeout=timeout)
        if reply["stale"] is not False:
            return False
        rows = reply["members"] if grouped else [reply]
        if len(rows) != (len(session.members) if grouped else 1):
            return False
        limits = []
        for row in rows:
            if row["stale"] is not False:
                return False
            for key in ("lease_until", "deadline"):
                value = row[key]
                if type(value) not in (int, float) or not math.isfinite(value):
                    return False
                limits.append(value)
        self.confirm(min(limits))
        return True

    # explicit cancellation permits cooperative cleanup only inside the confirmed lease window
    def stop_refused(self):
        with self.lock:
            if self.done.is_set():
                return
            self.session.begin_stop("stale_lease", time.time())
            grace = min(self.remaining(), self.session.kill_at - time.time())
        if grace > 0:
            self.done.wait(grace)

    def monitor(self):
        try:
            self.service()
        finally:
            self.expire()

    def service(self):
        delay = self.session.renew_every
        while not self.done.is_set():
            remaining = self.remaining()
            # Keep polling for cancellation at the normal cadence when no extension is possible.
            covered = self.session.lease_until >= self.session.deadline
            interval = remaining if covered else max(0.05, remaining / 2)
            if remaining <= 0 or self.done.wait(min(delay, interval)):
                break
            budget = self.remaining()
            if budget <= 0:
                break
            try:
                if not self.renew(min(budget, 2.0)):
                    self.stop_refused()
                    break
            except StaleOwner:
                self.error = "controller owner replaced"
                break
            except (OSError, ValueError, subprocess.TimeoutExpired) as error:
                self.error = f"{type(error).__name__}: {error}"[:2048]
                delay = min(0.1, self.session.renew_every / 4)
            else:
                self.error = None
                delay = self.session.renew_every
