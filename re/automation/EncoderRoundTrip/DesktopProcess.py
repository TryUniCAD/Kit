import os
import secrets
import subprocess

import pywintypes
import win32api
import win32event
import win32job
import win32process

from WindowsApi import KERNEL, create_suspended


class DesktopProcess:
    def __init__(self, argv, cwd, *, stdout=None, hold_stdin=False, allow_descendants=False, environment=None):
        self.job = win32job.CreateJobObject(None, f"Local\\KitDesktop-{secrets.token_hex(24)}")
        if win32api.GetLastError() == 183:
            self.job.Close()
            raise OSError("desktop job object already exists")
        self.handle = None
        self.returncode = None
        self.stdin = None
        source = None
        try:
            limits = win32job.QueryInformationJobObject(self.job, win32job.JobObjectExtendedLimitInformation)
            limits["BasicLimitInformation"]["LimitFlags"] = win32job.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
            if allow_descendants:
                limits["BasicLimitInformation"]["LimitFlags"] |= win32job.JOB_OBJECT_LIMIT_SILENT_BREAKAWAY_OK
            win32job.SetInformationJobObject(self.job, win32job.JobObjectExtendedLimitInformation, limits)
            if hold_stdin:
                source, writer = os.pipe()
                try:
                    self.stdin = os.fdopen(writer, "wb")
                except BaseException:
                    os.close(writer)
                    raise
            with open(os.devnull, "wb") as sink:
                output = (stdout if stdout is not None else sink).fileno()
                info = create_suspended(
                    argv, cwd, os.environ if environment is None else environment, output, output, int(self.job), stdin=source, hidden=True
                )
                self.handle = info.process
                self.pid = int(info.pid)
                try:
                    if win32process.ResumeThread(info.thread) != 1:
                        raise OSError("desktop process did not resume from initial suspension")
                finally:
                    KERNEL.CloseHandle(info.thread)
        except BaseException:
            self.close()
            raise
        finally:
            if source is not None:
                os.close(source)

    def poll(self):
        if self.returncode is None and win32event.WaitForSingleObject(self.handle, 0) == win32event.WAIT_OBJECT_0:
            self.returncode = win32process.GetExitCodeProcess(self.handle)
        return self.returncode

    def wait(self, timeout):
        if win32event.WaitForSingleObject(self.handle, int(timeout * 1000)) != win32event.WAIT_OBJECT_0:
            raise subprocess.TimeoutExpired("owned desktop process", timeout)
        return self.poll()

    def kill(self):
        try:
            win32process.TerminateProcess(self.handle, 1)
        except pywintypes.error:
            if self.poll() is None:
                raise
            return False
        return True

    def close(self):
        try:
            self.job.Close()
        finally:
            try:
                if self.handle is not None:
                    KERNEL.CloseHandle(self.handle)
                    self.handle = None
            finally:
                if self.stdin is not None:
                    self.stdin.close()
