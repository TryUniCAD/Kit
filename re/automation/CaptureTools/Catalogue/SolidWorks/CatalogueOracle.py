# SPDX-License-Identifier: MIT
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from time import monotonic, sleep, time

from ApplicationWorkers.SolidWorksAvailability import HoldMutex, IsSolidWorksRunning, OracleMutex
from Records import digest, read_record
from Sessions import write_private


class OracleWaitEnd(RuntimeError):
    pass


def WaitSeconds(host):
    seconds = host.get("desktop_oracle_wait_seconds", 0)
    if type(seconds) is not int or not 0 <= seconds <= 1800:
        raise ValueError("desktop oracle wait must be an integer from 0 to 1800 seconds")
    return seconds


def CheckPrepared(prepared):
    manifest = Path(prepared["manifest"])
    root = manifest.parent
    if root.resolve(strict=True) != root or root.is_symlink() or root.is_junction():
        raise ValueError("prepared catalogue root ownership changed")
    paths = [manifest]
    if manifest.is_symlink() or manifest.is_junction() or manifest.resolve(strict=True).parent != root:
        raise ValueError("prepared catalogue manifest ownership changed")
    if sha256(manifest.read_bytes()).hexdigest() != prepared["manifest_sha256"]:
        raise ValueError("prepared catalogue manifest changed while awaiting its oracle")
    rows = read_record(manifest)["cases"]
    if len(rows) != len(prepared["outputs"]):
        raise ValueError("prepared catalogue case roster changed")
    for row, output, pin in zip(rows, prepared["outputs"], prepared["configuration_sha256"], strict=True):
        output = Path(output)
        configuration = output / "ConfiguredCase.json"
        if row != {"configuration": str(configuration), "output": str(output)} or output.parent != root:
            raise ValueError("prepared catalogue case ownership changed")
        if any(path.is_symlink() or path.is_junction() or not path.resolve(strict=True).is_relative_to(root) for path in (output, configuration)):
            raise ValueError("prepared catalogue configuration escapes its owned directory")
        paths.extend((output, configuration))
        if sha256(configuration.read_bytes()).hexdigest() != pin:
            raise ValueError("prepared catalogue configuration changed while awaiting its oracle")
    if any(path.is_symlink() or path.is_junction() or not path.resolve(strict=True).is_relative_to(root) for path in paths):
        raise ValueError("prepared catalogue path escapes its owned directory")


@contextmanager
def CatalogueOracle(prepared, host, check=None):
    seconds = WaitSeconds(host)
    host_pin = digest(host)
    CheckPrepared(prepared)
    started = monotonic()
    receipt = {"started": time(), "requested_wait_seconds": seconds, "status": "waiting"}
    write_private(Path(prepared["manifest"]).parent / "OracleAdmission.json", receipt)
    try:
        while True:
            if check is not None:
                check()
            elapsed = monotonic() - started
            if seconds and elapsed >= seconds:
                raise OracleWaitEnd("bounded catalogue oracle wait expired before native admission")
            milliseconds = 0 if not seconds else max(0, min(250, int((seconds - elapsed) * 1000)))
            with HoldMutex(OracleMutex, milliseconds) as held:
                if held and not IsSolidWorksRunning():
                    if check is not None:
                        check()
                    if digest(host) != host_pin:
                        raise ValueError("catalogue host configuration changed while awaiting its oracle")
                    CheckPrepared(prepared)
                    if check is not None:
                        check()
                    if seconds and monotonic() - started >= seconds:
                        raise OracleWaitEnd("bounded catalogue oracle wait expired before native admission")
                    receipt.update(status="acquired", lock_wait_seconds=monotonic() - started)
                    write_private(Path(prepared["manifest"]).parent / "OracleAdmission.json", receipt)
                    yield receipt["lock_wait_seconds"]
                    receipt.update(status="completed")
                    return
            if seconds == 0:
                raise ValueError("preserve the existing SOLIDWORKS owner and use an idle native host")
            if monotonic() - started >= seconds:
                raise OracleWaitEnd("bounded catalogue oracle wait expired before native admission")
            sleep(min(0.1, max(0, seconds - (monotonic() - started))))
    except BaseException as error:
        receipt.update(status="not_admitted" if receipt["status"] == "waiting" else "phase_failed", failure=str(error))
        raise
    finally:
        receipt.update(ended=time(), elapsed_seconds=monotonic() - started)
        root = Path(prepared["manifest"]).parent
        if root.is_dir() and root.resolve(strict=True) == root and not root.is_symlink() and not root.is_junction():
            write_private(root / "OracleAdmission.json", receipt)
