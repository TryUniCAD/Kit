import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "re/automation"), str(ROOT / "src")]

from CatalogueReplay import capture_inputs, choose_cases
from CheckpointEvidence import PIN_FILES
from GapRepair.CatalogueBinding import validate_catalogue
from Investigator import CheckpointSmoke
from Investigator.Storage import digest, git, read, record
from Ledger import Ledger


def watcher(authority, output):
    subprocess.run([sys.executable, "-B", str(ROOT / "re/automation/EncoderRoundTrip/ProgressiveEvidence.py"),
                    "--authority", str(authority), "--sha256", digest(authority.read_bytes()), "--once"],
                   cwd=ROOT, timeout=180, check=True)
    return read(output / "Status.json")


def supervisor(work, store):
    directory = work / "DecodePool"
    directory.mkdir()
    schema = directory / "ResultSchema.json"
    record(schema, {"type": "object"})
    registry = directory / "Registry.json"
    record(registry, {"runners": {"catalogue.decode": {
        "pool": "inference", "argv": [sys.executable, "-B", str(ROOT / "re/automation/InferenceGrid/Authoring/DecodeWorker.py"), "{session}"],
        "result_schema": str(schema), "initial_peak_memory_mib": 256, "max_memory_mib": 1024,
    }}})
    config = directory / "Supervisor.json"
    record(config, {"state": str(directory / "State"), "controller": {"adapter": "a03", "store": str(store)},
                    "registry": str(registry), "pools": {"inference": {"max_sessions": 2}},
                    "worker": "progressive:fixture", "poll_seconds": 0.1, "stop_grace_seconds": 2,
                    "reserved_cpus": 0, "reserved_memory_mib": 0, "adaptive_limits": False})
    subprocess.run([sys.executable, "-B", str(ROOT / "re/automation/Supervisor.py"),
                    "--config", str(config), "run", "--idle-seconds", "1", "--max-seconds", "100"],
                   cwd=ROOT, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, check=True, timeout=130)


def exercise(work):
    work.mkdir()
    # Keep the existing decoder job queued for the actual supervisor process below.
    original = CheckpointSmoke.run_decoder
    CheckpointSmoke.run_decoder = lambda *args: None
    try:
        CheckpointSmoke.exercise(work)
    finally:
        CheckpointSmoke.run_decoder = original
    programme = work / "Programme"
    store = programme / "Catalogue/Store"
    output = work / "Watch"
    pins = {name: digest((programme / name).read_bytes()) for name in PIN_FILES}
    revision = git(ROOT, "rev-parse", "HEAD")
    admission = work / "WatcherAuthority.json"
    record(admission, {"schema": 1, "programme": str(programme), "pins": pins,
                       "native_root": str(ROOT), "native_revision": revision,
                       "controller_revision": revision, "directory": str(output)})
    before = watcher(admission, output)
    assert before["pending_decoders"] == 1 and not before["catalogues"]
    preparations = len(list((output / "Publications").glob("*/Prepared-*")))
    assert preparations == 1
    supervisor(work, store)
    after = watcher(admission, output)
    current, = after["catalogues"]
    report, _ = validate_catalogue(current)
    case, = choose_cases(report, [])
    capture_inputs(case, store)
    assert case[1]["attempts"] == 1 and case[2]["attempts"] == 1
    assert after["pending_decoders"] == 0 and after["decoder_counts"] == {"completed": 1}
    assert len(list((output / "Publications").glob("*/Prepared-*"))) == preparations
    with Ledger(store) as ledger:
        assert ledger.status("fixture:original")["jobs"][0]["state"] == "running"
    again = watcher(admission, output)
    assert again["catalogues"] == after["catalogues"]
    record(work / "WatcherProof.json", {
        "status": "passed", "actual_watcher_process": True, "actual_decoder_supervisor": True,
        "completed_catalogue_discoverable": True, "no_repeat_packing_on_restart": True,
        "original_batch_running": True, "native_cad_launches": 0,
    })


if __name__ == "__main__":
    exercise(Path(sys.argv[1]).resolve())
