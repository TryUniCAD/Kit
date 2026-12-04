from concurrent.futures import Future, ThreadPoolExecutor
import hashlib
import json
import math
from statistics import median
from pathlib import Path, PureWindowsPath
import subprocess
import sys
import time

from ApplicationWorkers.SolidWorksAvailability import HoldMutex, IsSolidWorksRunning, OracleMutex
from EncoderRoundTrip.DesktopSession import DesktopSession
from EncoderRoundTrip.DesktopReopens import prepare_reopens
from EncoderRoundTrip.Pipeline import ROLES
from EncoderRoundTrip.DesktopPreparation import prepare_streamed, prepare_wave
from EncoderRoundTrip.DesktopSourceCache import SourceDecodeCache
from EncoderRoundTrip.DesktopReceipts import ReceiptReplayError, attach_desktop_receipts
from EncoderRoundTrip.Solidworks import reconstruct
from NativeAcceptance.DesktopCaseRejected import DesktopCaseRejected
from NativeAcceptance.Records import FileHash, ReadBytes, WriteJson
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
    return rel, points, doc.feature_timeline[0].definition.length.value, digest


def measurement_record(wave, reference, expected_name):
    evidence = wave / expected_name
    if reference["path"] != evidence.relative_to(wave).as_posix():
        raise ValueError(f"unexpected native measurement evidence path: {reference['path']}")
    encoded = ReadBytes(evidence, 16 * 1024 * 1024)
    if hashlib.sha256(encoded).hexdigest() != reference["sha256"]:
        raise ValueError(f"native measurement evidence changed: {reference['path']}")
    return json.loads(encoded)


def finalization_evidence(trials, report, wave):
    evidence = report["evidence_directory"]
    if PureWindowsPath(evidence).name != evidence or evidence in ("", ".", ".."):
        raise ValueError("native measurement evidence directory must be a local directory")
    controls = {
        key: measurement_record(wave, report["controls"][key], f"{evidence}/control-{key}.json")
        for key in ("before", "after")
    }
    observations = {}
    for index, trial in enumerate(trials):
        if "preparation_failure" in trial:
            continue
        indexes = range(index, len(report["cases"]), len(trials))
        for idx, (source, digest) in zip(indexes, trial["prepared_hashes"].items(), strict=True):
            case = report["cases"][idx]
            if case["path"] != str(source.relative_to(wave.parent)) or case["source_sha256"] != digest:
                raise ValueError(f"native result does not bind canonical case {idx}")
            if "evidence" not in case:
                continue
            detail = measurement_record(wave, case["evidence"], f"{evidence}/case-{idx}-detail.json")
            fields = ("path", "source_sha256", "measurement_status", "status", "full_semantics_verified")
            if any(detail[key] != case[key] for key in fields):
                raise ValueError(f"native case evidence does not bind canonical case {idx}")
            if "measurement" in detail:
                name = f"{evidence}/case-{idx}-measurement.json"
                obs = measurement_record(wave, detail["measurement"], name)
                if obs["source_sha256"] != digest:
                    raise ValueError(f"native measurement does not bind canonical case {idx}")
                observations[idx] = (detail["measurement"], name)
            elif case["measurement_status"] == "passed":
                raise ValueError(f"passing native case has no measurement evidence: {idx}")
    return observations, controls


def complete_trial(trial, wave, observations, controls, indexes, points, original):
    from ObserveEncoderRoundTrip import expected_profile

    written = trial["generated"]
    directory = Path(trial["output"])
    checks = []
    candidates = {}
    for role, idx, depth in zip(
        ("native", "native_edit", *ROLES),
        indexes,
        (original, trial["depth_mm"], original, trial["depth_mm"]),
        strict=True,
    ):
        obs = measurement_record(wave, *observations[idx])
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
    passed = all(check["matched"] for check in checks)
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
                    "controls": controls,
                },
            )
        attach_desktop_receipts(directory)
    return passed


def finalize_trials(trials, report, wave, points, original, *, began, verify_seconds, eligible, workers):
    observations, controls = finalization_evidence(trials, report, wave) if eligible else ({}, {})

    def finalize(item):
        index, trial = item
        outcome = {"status": "incomplete"}
        if "preparation_failure" in trial:
            outcome = {"status": "failed", "preparation_failure": trial["preparation_failure"]}
        elif eligible:
            try:
                indexes = range(index, len(trials) * (2 + len(ROLES)), len(trials))
                cases = [report["cases"][case_index] for case_index in indexes]
                if all("evidence" in case for case in cases):
                    passed = all(
                        case["measurement_status"] == "passed" and case["status"] == "passed"
                        and case["full_semantics_verified"] is True
                        for case in cases
                    )
                    if passed:
                        passed = complete_trial(trial, wave, observations, controls, indexes, points, original)
                    outcome["status"] = "passed" if passed else "failed"
            except ReceiptReplayError as error:
                outcome = {"status": "failed", "receipt_failure": str(error)}
            except (OSError, ValueError, KeyError, TypeError, RuntimeError) as error:
                outcome = {"status": "failed", "finalization_failure": f"{type(error).__name__}: {error}"}
        return {
            "trial": trial["trial"], "depth_mm": trial["depth_mm"], "verification_seconds": verify_seconds,
            "total_seconds": time.monotonic() - began, "completed_at_epoch_seconds": time.time(),
            "batch": wave.name, **outcome,
        }

    indexed = sorted(enumerate(trials), key=lambda item: item[1]["trial"])
    if not eligible or workers == 1:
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


def ready_sample(output, path, digest):
    return {
        "path": str(path.relative_to(output)),
        "sha256": digest,
        "source_path": path,
        "load": path.read_bytes,
    }


def verify_wave(root, output, wave, session, trials, prepare, prepare_cases, schedule):
    preparation = {}

    def run_verification(samples, case_preparation):
        started = time.monotonic()
        report = VerifyBatch(
            root, "solidworks", samples, wave / "NativeVerification.json",
            local_only=True, local_measure=session.measure, prepare_cases=case_preparation,
            partial_desktop_cases=True,
        )
        return report, started, time.monotonic()

    if schedule == "wave":
        paths, timings = prepare(prepare_wave)
        samples = [
            ready_sample(output, path, trial["prepared_hashes"][path])
            for role_group in zip(*paths, strict=True)
            for path, trial in zip(role_group, trials, strict=True)
        ]
        report, started, ended = run_verification(samples, prepare_cases)
        return report, timings, started, ended, len(samples)

    roles = ("native", "native_edit", *ROLES)
    readiness = [[Future() for _ in roles] for _ in trials]
    publication = [None] * len(trials)
    samples = []
    for role, futures in zip(roles, zip(*readiness, strict=True), strict=True):
        for index, (trial, ready) in enumerate(zip(trials, futures, strict=True)):
            samples.append({
                "path": f"Trial{trial['trial']:03}/{role}.SLDPRT",
                "source_ready": ready,
                "load": lambda ready=ready: ready.result()["load"](),
                "trial_index": index,
                "role": role,
            })

    def publish(index, paths, error, *, global_failure=False):
        trial = trials[index]
        futures = readiness[index]
        if any(future.done() for future in futures):
            raise RuntimeError(f"duplicate preparation result for trial {trial['trial']}")
        if error is not None:
            reason = f"{type(error).__name__}: {error}"[:2048]
            if not global_failure:
                trial["preparation_failure"] = reason
            for future in futures:
                # Set independent exception objects because result() adds a traceback.
                future.set_exception(DesktopCaseRejected(reason, stage="preparation"))
        else:
            prepared = [
                {**ready_sample(output, path, trial["prepared_hashes"][path]),
                 "trial_index": index, "role": role}
                for path, role in zip(paths, roles, strict=True)
            ]
            publication[index] = {"trial": trial["trial"], "prepared_at_epoch_seconds": time.time()}
            for future, sample in zip(futures, prepared, strict=True):
                future.set_result(sample)

    def producer():
        preparation["started"] = time.monotonic()
        preparation["started_epoch"] = time.time()
        error = RuntimeError("streamed producer exited without publishing every trial")
        try:
            _, timings = prepare(prepare_streamed, on_trial=publish)
            if any(not futures[0].done() for futures in readiness):
                raise error
            preparation["timings"] = timings
        except BaseException as failure:
            error = failure
            raise
        finally:
            for index, futures in enumerate(readiness):
                if not futures[0].done():
                    publish(index, None, error, global_failure=True)
            preparation["ended"] = time.monotonic()
            preparation["ended_epoch"] = time.time()

    def streamed_cases(inputs):
        # VerifyBatch starts this callback only after its healthy before control.
        with ThreadPoolExecutor(max_workers=1, thread_name_prefix="desktop-preparation") as pool:
            job = pool.submit(producer)
            case_measures = prepare_cases(inputs)
            job.result()
            return case_measures

    report, started, ended = run_verification(samples, streamed_cases)
    overlap = max(
        0.0, min(ended, preparation.get("ended", ended)) - max(started, preparation.get("started", ended))
    )
    timings = {
        **preparation.get("timings", {}),
        "preparation_verification_overlap_seconds": overlap,
        "preparation_timeline": {
            "started_at_epoch_seconds": preparation.get("started_epoch"),
            "finished_at_epoch_seconds": preparation.get("ended_epoch"),
            "ready": [entry for entry in publication if entry is not None],
        },
    }
    return report, timings, started, ended, len(samples)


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
    preparation_schedule="wave",
):
    if native_schedule not in ("staggered", "phased"):
        raise ValueError("native schedule must be staggered or phased")
    if source_cache_mode not in ("on", "off"):
        raise ValueError("source cache must be on or off")
    if preparation_schedule not in ("wave", "streamed"):
        raise ValueError("preparation schedule must be wave or streamed")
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
        rel, points, original, source_sha256 = source_plan(root, source, output)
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
            "preparation_schedule": preparation_schedule,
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
                    def prepare(run_preparation, **kwargs):
                        if FileHash(source) != source_sha256:
                            raise ValueError("writer source bytes differ from the pinned campaign input")
                        if run_preparation is prepare_streamed:
                            kwargs["expected_source_sha256"] = source_sha256
                        return run_preparation(
                            root, source, rel, reader, trials, items, template, session, workers,
                            author_group_size, capacity.offline_width(len(trials), writer_workers), wave,
                            source_cache=cached_source, **kwargs,
                        )

                    def prepare_cases(inputs):
                        return prepare_reopens(
                            session,
                            inputs,
                            workers,
                            reopen_group_size,
                            editor_group_size,
                            comparison_workers,
                            comparison_capacity=lambda ready: capacity.offline_width(ready, comparison_workers),
                            schedule=native_schedule,
                        )

                    report, timings, verify_start, verify_end, case_count = verify_wave(
                        root, output, wave, session, trials, prepare, prepare_cases, preparation_schedule,
                    )
                    verify_s = verify_end - verify_start
                    if FileHash(source) != source_sha256 or any(
                        trial["generated"]["source_sha256"] != source_sha256
                        for trial in trials if "generated" in trial
                    ):
                        raise ValueError("writer source bytes differ from the pinned campaign input")
                    if not report.get("controls_healthy") or not report.get("sources_unchanged"):
                        raise ValueError(
                            "unhealthy verification controls or source drift: "
                            + str(wave / "NativeVerification.json")
                        )
                    eligible = (
                        not report.get("error")
                        and len(report["cases"]) == case_count
                    )
                    complete = eligible and all(
                        "evidence" in case and case["measurement_status"] == "passed"
                        for case in report["cases"]
                    )
                    finalization_workers = capacity.offline_width(len(trials), comparison_workers) if eligible else 1
                    summary["trials"].extend(finalize_trials(
                        trials, report, wave,
                        points, original, began=began, verify_seconds=verify_s,
                        eligible=eligible, workers=finalization_workers,
                    ))
                    summary["waves"].append(
                        {
                            "trials": len(trials),
                            "verification_complete": complete,
                            **({"verification_error": report["error"]} if report.get("error") else {}),
                            "finalization_workers": finalization_workers,
                            **timings,
                            "checks_and_receipts_seconds": time.monotonic() - verify_end,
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
