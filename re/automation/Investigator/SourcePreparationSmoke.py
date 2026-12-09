import os
import shlex
import signal
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "re/automation"), str(ROOT / "src"), str(ROOT)]
from Investigator.Source import Sources
from Investigator.Storage import git, read, record
from Processes import process_start
from tests.Research.SupervisorClient import FixtureJob, SessionHost


SOURCE = "src/convert/adapters/solidworks/ReadFixture.py"
DOC = "Documentation/Fixture.md"


def smudge(work):
    data = sys.stdin.buffer.read()
    if not (work / "Release").exists():
        record(work / "Smudge.json", {"pid": os.getpid()})
        until = time.monotonic() + 120
        while not (work / "Release").exists() and time.monotonic() < until:
            time.sleep(0.1)
    sys.stdout.buffer.write(data)


def worker(work, session):
    packet = read(session / "job.json")
    sources = Sources(work / "Origin", work / "Proposal", read(work / "Fixture.json")["revision"])
    assert sources.read(SOURCE)["text"] == "value = 7"
    assert sources.read(DOC)["text"] == "fixture documentation"
    record(work / "Materialized.json", {"attempt": packet["attempt"]})
    record(session / "result.json", {"outcome": "completed", "reason": "owned source checkout materialized",
                                    "records": {"count": 2, "inputs": [], "tokenless": True}})


def exercise(work):
    origin = work / "Origin"
    origin.mkdir(parents=True)
    git(origin, "init")
    for path, content in ((SOURCE, "value = 7\n"), (DOC, "fixture documentation\n"),
                          (".gitattributes", SOURCE + " filter=kit-delayed\n")):
        target = origin / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    git(origin, "add", ".")
    git(origin, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-m", "Fixture")
    revision = git(origin, "rev-parse", "HEAD")
    record(work / "Fixture.json", {"revision": revision})
    git(origin, "config", "filter.kit-delayed.smudge", shlex.join([
        Path(sys.executable).as_posix(), ROOT.joinpath("re/automation/Investigator/SourcePreparationSmoke.py").as_posix(),
        "--smudge", work.as_posix()]))
    git(origin, "config", "filter.kit-delayed.required", "true")
    host = SessionHost(work, {"source": 1}, {"fixture.source": "source"})
    registry = read(work / "Runners.json")
    registry["runners"]["fixture.source"]["argv"] = [
        sys.executable, str(Path(__file__)), "--worker", str(work), "{session}"]
    record(work / "Runners.json", registry)
    host.SubmitJobs([FixtureJob("same-source", "fixture.source", lease_seconds=20)])
    child = host.StartRun("--idle-seconds", "1", "--max-seconds", "105")
    try:
        owned = host.WaitSession("same-source", Timeout=45)
        until = time.monotonic() + 40
        while not (work / "Smudge.json").exists():
            if child.poll() is not None or time.monotonic() > until:
                raise RuntimeError("actual Git smudge filter did not start")
            time.sleep(0.1)
        proposal = work / "Proposal"
        assert read(proposal / "SourcePreparation.json")["state"] == "sparse_ready"
        assert not (proposal / "Checkout.json").exists()
        materialized_doc = proposal / "Worktree" / DOC
        prior_doc = materialized_doc.read_bytes()
        prior_mtime = materialized_doc.stat().st_mtime_ns
        filter_pid = read(work / "Smudge.json")["pid"]
        filter_start = process_start(filter_pid, live=True)
        assert filter_start is not None
        assert process_start(owned["pid"], live=True) == owned["process_start"]
        os.kill(owned["pid"], signal.SIGTERM)
        output, error = child.communicate(timeout=110)
        if child.returncode:
            raise RuntimeError(error)
    finally:
        if child.poll() is None:
            (work / "Release").touch()
            child.communicate(timeout=115)
    interrupted = host.ReadJob("same-source")
    assert (interrupted["state"], interrupted["attempts"]) == ("queued", 1), (interrupted, output)
    assert not (proposal / "Checkout.json").exists()
    assert process_start(filter_pid, live=True) != filter_start
    (work / "Release").touch()
    events = host.RunIdle(IdleSeconds=4, MaxSeconds=60)
    job = host.ReadJob("same-source")
    assert (job["state"], job["attempts"]) == ("completed", 2), (job, events)
    assert read(work / "Materialized.json")["attempt"] == 2
    assert read(proposal / "Checkout.json")["revision"] == revision
    assert materialized_doc.read_bytes() == prior_doc and materialized_doc.stat().st_mtime_ns == prior_mtime
    assert not list(work.rglob("Request.json"))
    record(work / "Proof.json", {"status": "passed", "real_git": True, "real_supervisor": True,
                                 "checkout_interrupted": True, "completed_attempt": 2, "model_requests": 0})


if __name__ == "__main__":
    if sys.argv[1] == "--smudge":
        smudge(Path(sys.argv[2]))
    elif sys.argv[1] == "--worker":
        worker(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        exercise(Path(sys.argv[1]).resolve())
