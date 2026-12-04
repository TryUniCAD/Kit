from contextlib import contextmanager
import time

from ApplicationWorkers.SolidWorksAvailability import HoldMutex


AUTHOR_SAVE_TIMEOUT_MS = 45_000


class AuthorSaveTimeout(TimeoutError):
    def __init__(self, wait_seconds):
        super().__init__("SOLIDWORKS author save mutex deadline was exceeded")
        self.wait_seconds = wait_seconds


@contextmanager
def author_save_lock(campaign_token):
    if len(campaign_token) != 48 or any(ch not in "0123456789abcdef" for ch in campaign_token):
        raise ValueError("invalid desktop author save campaign identity")
    started = time.monotonic()
    with HoldMutex(r"Local\KitDesktopAuthorSave-" + campaign_token, AUTHOR_SAVE_TIMEOUT_MS) as held:
        waited = time.monotonic() - started
        if not held:
            raise AuthorSaveTimeout(waited)
        yield waited
