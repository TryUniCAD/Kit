from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from multiprocessing import get_context
from pathlib import Path
from time import monotonic

from EncoderRoundTrip.DesktopAuthors import build_controls
from EncoderRoundTrip.Pipeline import ROLES, run_round_trip
from NativeAcceptance.Records import FileHash, WriteJson


def generate_candidate(root, source, output, depth):
    result = run_round_trip(root, source, output, "solidworks", {"dimension": "depth", "value_mm": depth})
    if result["status"] != "awaiting_native":
        raise ValueError(f"writer did not generate both candidates for {output.parent.name}")
    return result


def prepare_wave(
    root, source, rel, reader, trials, items, template, session, workers, author_group_size, writer_workers, wave,
    *, source_cache=None,
):
    if not trials or not 1 <= writer_workers <= 32:
        raise ValueError("expected a nonempty preparation batch and 1–32 writer workers")

    def author():
        started = monotonic()
        paths, records = build_controls(session, items, template, workers, author_group_size)
        WriteJson(wave / "Author.json", records[0] if len(records) == 1 else {"sessions": records})
        return paths, records, monotonic() - started

    def write():
        started = monotonic()
        requests = [(root, source, Path(row["output"]) / "Writer", row["depth_mm"]) for row in trials]
        width = min(writer_workers, len(requests))
        with ProcessPoolExecutor(max_workers=width, mp_context=get_context("spawn")) as pool:
            jobs = [pool.submit(generate_candidate, *request) for request in requests]
            generated = [job.result() for job in jobs]
        return generated, monotonic() - started

    started = monotonic()
    with ThreadPoolExecutor(max_workers=2) as pool:
        build_job = pool.submit(author)
        write_job = pool.submit(write)
        reader_started = monotonic()
        if source_cache is None:
            for row in trials:
                reader.decode([rel], Path(row["output"]) / "Decoded", batch=False)
            reader_work = {"reader_decodes": len(trials), "reader_cache_hits": 0,
                           "reader_decode_seconds": monotonic() - reader_started}
        else:
            reader_work = source_cache.decode_trials(reader, source, rel, trials)
        reader_seconds = monotonic() - reader_started
        native_paths, author_records, build_seconds = build_job.result()
        generations, writer_seconds = write_job.result()

    staging_started = monotonic()
    expected_hashes = {file["name"]: file["sha256"] for record in author_records for file in record["files"]}
    paths = []
    for row, generated in zip(trials, generations, strict=True):
        row["generated"] = generated
        names = [f"Trial{row['trial']:03}{kind}.SLDPRT" for kind in ("Source", "Edited")]
        controls = [native_paths[name] for name in names]
        candidates = [Path(row["output"]) / "Writer" / (role + ".SLDPRT") for role in ROLES]
        hashes = [expected_hashes[name] for name in names] + [
            generated["candidate_sha256"][role] for role in ROLES
        ]
        ordered_paths = controls + candidates
        if any(FileHash(path) != digest for path, digest in zip(ordered_paths, hashes, strict=True)):
            raise ValueError(f"prepared input bytes changed for trial {row['trial']}")
        row["prepared_hashes"] = dict(zip(ordered_paths, hashes, strict=True))
        paths.append(ordered_paths)

    ended = monotonic()
    return paths, {
        "reader_seconds": reader_seconds,
        **reader_work,
        "build_seconds": build_seconds,
        "writer_and_staging_seconds": writer_seconds + ended - staging_started,
        "preparation_wall_seconds": ended - started,
    }
