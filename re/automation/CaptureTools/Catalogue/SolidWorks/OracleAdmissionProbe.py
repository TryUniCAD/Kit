# SPDX-License-Identifier: MIT
from hashlib import sha256
from pathlib import Path
import sys
from time import monotonic, sleep, time

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from ApplicationWorkers.SolidWorksAvailability import HoldMutex, OracleMutex
from CaptureTools.Catalogue.SolidWorks.CatalogueOracle import CatalogueOracle, OracleWaitEnd
from CaptureTools.Catalogue.SolidWorks.PrepareBatch import PrepareBatch
from CaptureTools.Catalogue.SolidWorks.DesktopCatalogue import RunDesktopPhases
from InferenceGrid.Authoring.OracleSession import OracleSession
from Sessions import write_private


def main():
    mode = sys.argv[1]
    if mode not in {"hold", "wait", "cancel", "alter", "expire", "legacy", "deadline", "pool", "input", "job"}:
        raise ValueError("unsupported oracle admission process scenario")
    root = Path.cwd().resolve()
    if mode == "hold":
        with HoldMutex(OracleMutex) as held:
            if not held:
                raise RuntimeError("integration process could not acquire the real desktop mutex")
            write_private(root / "Held.json", {"held": True})
            deadline = monotonic() + 30
            while not (root / "Release.json").exists() and monotonic() < deadline:
                sleep(0.05)
        return
    prepared = PrepareBatch([{"recipe": "P01", "parameters": {"width_mm": 37}}], root / "Prepared")
    session = root / "State" / "sessions" / "Probe"
    session.mkdir(parents=True)
    host = root / "Host.json"
    configuration = {"desktop_workers": 1, "verification_mode": "fresh_process", "desktop_oracle_wait_seconds": 1 if mode == "expire" else 0 if mode == "legacy" else 15}
    write_private(host, configuration)
    write_private(session / "job.json", {"scenario": mode})
    (session / "inputs").mkdir()
    write_private(session / "inputs" / "Case.json", {"recipe": "P01"})
    packet = {"stop_at": time() + (4 if mode == "deadline" else 20), "inputs": {"cases": {"path": "inputs/Case.json", "sha256": sha256((session / "inputs" / "Case.json").read_bytes()).hexdigest()}}}
    write_private(session / "job.json", packet)
    control = OracleSession(session, host, packet, configuration)
    write_private(root / "Ready.json", {"manifest": str(prepared["manifest"]), "configuration": str(prepared["outputs"][0] / "ConfiguredCase.json")})
    started = monotonic()
    try:
        if mode == "wait":
            with CatalogueOracle(prepared, configuration, control) as waited:
                write_private(root / "Admitted.json", {"wait_seconds": waited})
        else:
            RunDesktopPhases(prepared, configuration, control)
    except (OracleWaitEnd, ValueError) as error:
        write_private(root / "Finished.json", {"admitted": False, "reason": str(error), "seconds": monotonic() - started})
    else:
        write_private(root / "Finished.json", {"admitted": True, "seconds": monotonic() - started})


if __name__ == "__main__":
    main()
