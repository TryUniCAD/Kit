import os

import pywintypes
import win32api
import win32con
import win32job

from WindowsProcess import WindowsProcess


class WindowsReaderProcess:
    def __init__(self, arguments, root, errors):
        source, self.input = os.pipe()
        self.output, target = os.pipe()
        self.worker = None
        self.peer = None
        try:
            self.worker = WindowsProcess(arguments, root, dict(os.environ), target, errors.fileno(), stdin=source)
            self.pid = self.worker.pid
            self.stdin = os.fdopen(self.input, 'w', encoding='utf-8', buffering=1)
            self.stdout = os.fdopen(self.output, 'r', encoding='utf-8')
        except BaseException:
            if self.worker is not None:
                self.worker.close()
            for descriptor in (self.input, self.output):
                try:
                    os.close(descriptor)
                except OSError:
                    # A stream wrapper may already own and have closed this descriptor.
                    pass
            raise
        finally:
            os.close(source)
            os.close(target)

    @property
    def returncode(self):
        return self.worker.returncode

    def owns_pid(self, pid):
        try:
            peer = win32api.OpenProcess(win32con.PROCESS_QUERY_LIMITED_INFORMATION | win32con.SYNCHRONIZE, False, pid)
        except pywintypes.error:
            return False
        if not win32job.IsProcessInJob(peer, self.worker.job):
            peer.Close()
            return False
        self.peer = peer
        return True

    def poll(self):
        return self.worker.poll()

    def wait(self, timeout=None):
        return self.worker.wait(timeout)

    def terminate(self):
        self.worker.signal(9)

    kill = terminate

    def release(self):
        try:
            self.worker.finish()
        finally:
            if self.peer is not None:
                self.peer.Close()
                self.peer = None
            self.worker.close()
