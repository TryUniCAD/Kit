from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import math
from statistics import median
from pathlib import Path
import subprocess
import sys
import time

from ApplicationWorkers.SolidWorksAvailability import HoldMutex, IsSolidWorksRunning, OracleMutex
from EncoderRoundTrip.DesktopSession import DesktopSession
from EncoderRoundTrip.DesktopReopens import prepare_reopens
from EncoderRoundTrip.Pipeline import ROLES
from EncoderRoundTrip.DesktopPreparation import prepare_wave
from EncoderRoundTrip.DesktopSourceCache import SourceDecodeCache
from EncoderRoundTrip.DesktopReceipts import ReceiptReplayError, attach_desktop_receipts
from EncoderRoundTrip.Solidworks import reconstruct
from NativeAcceptance.Records import ReadBytes, ReadJson, WriteJson
from NativeAcceptance.VerifyBatch import VerifyBatch
from SolidworksReadClient import SolidworksReadClient
from convert import open_document


def pinned_blob(root, revision, path, data):
    rel = path.relative_to(root).as_posix()
    blob = subprocess.check_output(
        ["git", "--no-replace-objects", "rev-parse", revision + ":" + rel], cwd=root, text=True, timeout=15
    ).strip()
    if (
        subprocess.check_output(["git", "hash-object", "--stdin"], cwd=root, input=data, timeout=15)
        .decode()
        .strip()
        != blob
    ):
        raise ValueError(f"benchmark input differs from its pinned Git blob: {rel}")
    return blob


def source_plan(root, source, out):
    rel = source.relative_to(root).as_posix()
    data = ReadBytes(source)
    digest = hashlib.sha256(data).hexdigest()
    rev = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True, timeout=15).strip()
    blob = pinned_blob(root, rev, source, data)
    manifest_path = source.parent / "manifest.json"
    manifest_data = ReadBytes(manifest_path, 16 * 1024 * 1024)
    pinned_blob(root, rev, manifest_path, manifest_data)
    manifest = json.loads(manifest_data)
    if (
        source.stem not in ROLES
        or manifest.get("application") != "solidworks"
        or manifest.get("candidate_sha256", {}).get(source.stem) != digest
    ):
        raise ValueError(
            "benchmark expects a pinned SOLIDWORKS round-trip candidate with its writer manifest"
        )
    WriteJson(
        out / "Corpus.json",
        {
            "manifest_version": 1,
            "source_revision": rev,
            "assets": [
                {
                    "kind": "native",
                    "format": "sldprt",
                    "path": rel,
                    "git_blob": blob,
                    "size_bytes": len(data),
                    "sha256": digest,
                    "prefix_hex": data[:16].hex(),
                    "split": "discovery",
                    "producer": "kit",
                    "capture_authorship": "kit_generated",
                }
            ],
        },
    )
    doc = reconstruct(
        open_document(data, source_format="solidworks.sldprt", strict=True), str(out / "Source.SLDPRT")
    )
    (sketch,) = doc.sketches
    (loop,) = sketch.closed_profile_entity_ids
    entities = {e.id: e for e in sketch.entities}
    points = [[entities[k].geometry.start.x / 1000, entities[k].geometry.start.y / 1000] for k in loop]
    return rel, points, doc.feature_timeline[0].definition.length.value


def complete_trial(trial, report, evidence, indexes, points, original):
    from ObserveEncoderRoundTrip import expected_profile

    written = trial["generated"]
    directory = Path(trial["output"])
    passed = all(
        report["cases"][idx].get("full_semantics_verified") and report["cases"][idx]["status"] == "passed"
        for idx in indexes
    )
    checks = []
    candidates = {}
    for role, idx, depth in zip(
        ("native", "native_edit", *ROLES),
        indexes,
        (original, trial["depth_mm"], original, trial["depth_mm"]),
        strict=True,
    ):
        obs = ReadJson(evidence / f"case-{idx}-measurement.json")
        bodies = obs["rebuilt"]["bodies"]
        pred = expected_profile(points, depth / 1000)
        expected = {
            "volume_mm3": pred["volume_m3"] * 1e9,
            "center_mm": [v * 1000 for v in pred["centre_of_mass_m"]],
            **{k: pred[k] for k in ("faces", "edges", "vertices")},
        }
        measured = [{k: body[k] for k in expected} for body in bodies]
        geometry_matches = len(measured) == 1
        if geometry_matches:
            body = measured[0]
            geometry_matches = (
                math.isclose(body["volume_mm3"], expected["volume_mm3"], rel_tol=1e-9, abs_tol=1e-6)
                and len(body["center_mm"]) == len(expected["center_mm"])
                and all(
                    math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-6)
                    for a, b in zip(body["center_mm"], expected["center_mm"], strict=True)
                )
                and all(body[k] == expected[k] for k in ("faces", "edges", "vertices"))
            )
        checks.append(
            {
                "role": role,
                "case": idx,
                "matched": geometry_matches,
                "expected": expected,
                "measured_bodies": measured,
            }
        )
        if role in ROLES:
            candidates[role] = obs
    WriteJson(directory / "IndependentChecks.json", checks)
    passed = passed and all(check["matched"] for check in checks)
    if passed:
        for role, obs in candidates.items():
            path = directory / (role + "-measurement.json")
            receipt = {
                k: written[k] for k in ("application", "sdk_revision", "source_sha256", "run_fingerprint")
            }
            WriteJson(
                path,
                {
                    **receipt,
                    "schema": 1,
                    "role": role,
                    "candidate_sha256": written["candidate_sha256"][role],
                    "candidate": obs,
                    "controls": {k: ReadJson(evidence / f"control-{k}.json") for k in ("before", "after")},
                },
            )
        attach_desktop_receipts(directory)
    return passed


def finalize_trials(trials, report, evidence, points, original, *, began, verify_seconds, batch, complete, workers):
    def finalize(item):
        index, trial = item
        outcome = {"status": "incomplete"}
        if complete:
            try:
                indexes = range(index, len(report["cases"]), len(trials))
                passed = complete_trial(trial, report, evidence, indexes, points, original)
                outcome["status"] = "passed" if passed else "failed"
            except ReceiptReplayError as error:
                outcome = {"status": "failed", "receipt_failure": str(error)}
            except (OSError, ValueError, KeyError, TypeError, RuntimeError) as error:
                outcome = {"status": "failed", "finalization_failure": f"{type(error).__name__}: {error}"}
        return {
            "trial": trial["trial"], "depth_mm": trial["depth_mm"], "verification_seconds": verify_seconds,
            "total_seconds": time.monotonic() - began, "completed_at_epoch_seconds": time.time(),
            "batch": batch, **outcome,
        }

    indexed = sorted(enumerate(trials), key=lambda item: item[1]["trial"])
    if not complete or workers == 1:
        return list(map(finalize, indexed))
    with ThreadPoolExecutor(max_workers=min(workers, len(indexed))) as pool:
        return list(pool.map(finalize, indexed))


def campaign_timings(summary):
    trials = [r for r in summary["trials"] if r["status"] != "incomplete"]
    waves = [w for w in summary["waves"] if w.get("verification_complete", True)]
    passed = sum(trial["status"] == "passed" for trial in trials)
    elapsed = summary["elapsed_seconds"]
    return {
        "attempted_trials": len(summary["trials"]),
        "completed_trials": len(trials),
        "passed_trials": passed,
        "verified_trials_per_hour": 3600 * passed / elapsed if elapsed > 0 else None,
        "median_trial_seconds": (
            {
                name: median(trial[name] for trial in trials)
                for name in ("verification_seconds", "total_seconds")
            }
            if trials
            else {}
        ),
        "median_batch_stage_seconds": (
            {name: median(wave[name] for wave in waves) for name in waves[0] if name.endswith("_seconds")}
            if waves
            else {}
        ),
        "median_batch_seconds_per_trial": (
            {
                name: median(wave[name] / wave["trials"] for wave in waves)
                for name in ("verification_seconds", "total_seconds")
            }
            if waves
            else {}
        ),
    }


def run_batch(
    root,
    source,
    output,
    depths,
    template,
    batch_size,
    workers,
    attempts,
    launch_offset=6.0,
    keep_ready=True,
    author_group_size=None,
    editor_group_size=None,
    reopen_group_size=None,
    writer_workers=None,
    comparison_workers=None,
    *,
    native_schedule="phased",
    source_cache_mode="on",
):
    if native_schedule not in ("staggered", "phased"):
        raise ValueError("native schedule must be staggered or phased")
    if source_cache_mode not in ("on", "off"):
        raise ValueError("source cache must be on or off")
    batch_size = min(len(depths), 64) if batch_size is None else batch_size
    workers = min(32, max(2, batch_size)) if workers is None else workers
    if not (1 <= len(depths) <= 128 and 1 <= batch_size <= 64 and 1 <= workers <= 32 and 1 <= attempts <= 3):
        raise ValueError("expected 1–128 trials, 1–64 per batch, 1–32 workers and 1–3 attempts")
    author_group_size = (
        (4 if batch_size <= 2 else min(32, 2 * math.ceil(min(len(depths), batch_size) / workers)))
        if author_group_size is None
        else author_group_size
    )
    if editor_group_size is None:
        editor_group_size = (
            1 if batch_size <= 2 else min(16, max(2, math.ceil(min(len(depths), batch_size) * 4 / workers)))
        )
    reopen_group_size = max(4, editor_group_size) if reopen_group_size is None else reopen_group_size
    if writer_workers is None:
        writer_workers = 1 if batch_size <= 2 else 32
    if comparison_workers is None:
        comparison_workers = 1 if batch_size <= 2 else 32
    if (
        not all(1 <= n <= 32 for n in (author_group_size, editor_group_size, reopen_group_size))
        or not 1 <= writer_workers <= 32
        or not 1 <= comparison_workers <= 32
    ):
        raise ValueError(
            "expected 1–32 files per native instance, 1–32 writer workers and 1–32 comparison workers"
        )
    if not all(math.isfinite(v) and v > 0 for v in depths):
        raise ValueError("depths must be finite and positive")
    if not math.isfinite(launch_offset) or not 0 <= launch_offset <= 60:
        raise ValueError("launch offset must be between zero and sixty seconds")
    start = time.monotonic()
    if sys.platform != "win32":
        raise ValueError("desktop batches require a licensed Windows SOLIDWORKS host")
    tooling = str(root / "re/tooling/sw2026")
    if tooling not in sys.path:
        sys.path.insert(0, tooling)
    template = template.resolve(strict=True)
    source = source.resolve(strict=True)
    output = output.resolve()
    with HoldMutex(OracleMutex) as held:
        if not held or IsSolidWorksRunning():
            raise ValueError("desktop already has a SOLIDWORKS owner")
        output.mkdir(parents=True, exist_ok=False)
        rel, points, original = source_plan(root, source, output)
        from EncoderRoundTrip.DesktopCapacity import DesktopCapacity

        capacity = DesktopCapacity(output, workers)
        session = DesktopSession(output, attempts, launch_offset, keep_ready, capacity=capacity)
        summary = {
            "status": "running",
            "workers": workers,
            "files_per_builder": author_group_size,
            "files_per_editor": editor_group_size,
            "files_per_reopen": reopen_group_size,
            "writer_workers": writer_workers,
            "comparison_workers": comparison_workers,
            "native_schedule": native_schedule,
            "source_cache": source_cache_mode,
            "requested_trials": len(depths),
            "launch_offset_seconds": launch_offset,
            "keep_ready": keep_ready,
            "batch_size": batch_size,
            "trials": [],
            "waves": [],
        }
        WriteJson(output / "BatchResult.json", summary)
        try:
            with capacity, session, SolidworksReadClient(root, manifest=output / "Corpus.json") as reader:
                cached_source = SourceDecodeCache(reader, source, rel) if source_cache_mode == "on" else None
                for offset in range(0, len(depths), batch_size):
                    wave = output / f"Batch{offset//batch_size+1:03}"
                    wave.mkdir()
                    began = time.monotonic()
                    trials = []
                    items = []
                    for j, depth in enumerate(depths[offset : offset + batch_size], offset + 1):
                        directory = output / f"Trial{j:03}"
                        directory.mkdir()
                        row = {"trial": j, "depth_mm": depth, "output": str(directory)}
                        trials.append(row)
                        for label, value in (("Source", original), ("Edited", depth)):
                            items.append(
                                {
                                    "name": f"Trial{j:03}{label}.SLDPRT",
                                    "depth_m": value / 1000,
                                    "points": points,
                                }
                            )
                    paths, timings = prepare_wave(
                        root,
                        source,
                        rel,
                        reader,
                        trials,
                        items,
                        template,
                        session,
                        workers,
                        author_group_size,
                        capacity.offline_width(len(trials), writer_workers),
                        wave,
                        source_cache=cached_source,
                    )
                    interleaved = [p for role_group in zip(*paths, strict=True) for p in role_group]
                    prepared_hashes = {p: h for row in trials for p, h in row["prepared_hashes"].items()}
                    samples = [
                        {
                            "path": str(p.relative_to(output)),
                            "sha256": prepared_hashes[p],
                            "source_path": p,
                            "load": p.read_bytes,
                        }
                        for p in interleaved
                    ]
                    verify_start = time.monotonic()
                    report = VerifyBatch(
                        root,
                        "solidworks",
                        samples,
                        wave / "NativeVerification.json",
                        local_only=True,
                        local_measure=session.measure,
                        prepare_cases=lambda inputs: prepare_reopens(
                            session,
                            inputs,
                            workers,
                            reopen_group_size,
                            editor_group_size,
                            comparison_workers,
                            comparison_capacity=lambda ready: capacity.offline_width(ready, comparison_workers),
                            schedule=native_schedule,
                        ),
                    )
                    verify_s = time.monotonic() - verify_start
                    if not report.get("controls_healthy") or not report.get("sources_unchanged"):
                        raise ValueError(
                            "unhealthy verification controls or source drift: "
                            + str(wave / "NativeVerification.json")
                        )
                    complete = (
                        not report.get("error")
                        and len(report["cases"]) == len(samples)
                        and all("evidence" in case for case in report["cases"])
                    )
                    finalization_workers = capacity.offline_width(len(trials), comparison_workers) if complete else 1
                    summary["trials"].extend(finalize_trials(
                        trials, report, wave / report["evidence_directory"] if complete else None,
                        points, original, began=began, verify_seconds=verify_s, batch=wave.name,
                        complete=complete, workers=finalization_workers,
                    ))
                    summary["waves"].append(
                        {
                            "trials": len(trials),
                            "verification_complete": complete,
                            "finalization_workers": finalization_workers,
                            **timings,
                            "checks_and_receipts_seconds": time.monotonic() - verify_start - verify_s,
                            "verification_seconds": verify_s,
                            "total_seconds": time.monotonic() - began,
                        }
                    )
                    WriteJson(output / "BatchResult.json", summary)
            summary["status"] = (
                "passed" if all(t["status"] == "passed" for t in summary["trials"]) else "failed"
            )
        except Exception as error:
            summary.update(status="failed", error=str(error))
            raise
        finally:
            summary["elapsed_seconds"] = time.monotonic() - start
            summary["timing_summary"] = campaign_timings(summary)
            summary["capacity"] = capacity.summary
            WriteJson(output / "BatchResult.json", summary)
    return summary
