from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from multiprocessing import get_context

from NativeAcceptance.CompareDocument import CompareDocument
from NativeAcceptance.Records import ReadBytes


def observation_key(payload_sha256, observation, configuration):
    if observation["source_sha256"] != payload_sha256:
        raise ValueError("offline comparison source hash differs from the native observation")
    rebuilt = json.dumps(observation["rebuilt"], sort_keys=True, separators=(",", ":"), allow_nan=False)
    return (
        payload_sha256,
        observation["nonce"],
        observation.get("editor_source") or observation["reopen_source"],
        configuration,
        hashlib.sha256(rebuilt.encode()).hexdigest(),
    )


def compare_snapshot(path, key, rebuilt):
    from convert import open_document

    digest, _, _, configuration, _ = key
    payload = ReadBytes(path)
    if hashlib.sha256(payload).hexdigest() != digest:
        raise ValueError("offline comparison snapshot differs from its native input pin")
    document = open_document(
        payload,
        source_format="solidworks.sldprt",
        configuration=configuration,
        strict=True,
        include_brep=True,
        include_tessellation=False,
    )
    neutral_sha256 = hashlib.sha256(document.to_json(indent=None).encode()).hexdigest()
    return neutral_sha256, CompareDocument(document, rebuilt, "solidworks")


def collect_comparisons(samples, originals, reopens, workers):
    jobs = []
    for index, (folder, observation) in enumerate(originals):
        sample = samples[index]
        key = observation_key(sample["sha256"], observation, sample.get("configuration"))
        jobs.append((index, folder / observation["editor_source"], key, observation["rebuilt"]))
    for (index, _), (folder, observation) in reopens.items():
        configuration = samples[index].get("configuration")
        key = observation_key(observation["source_sha256"], observation, configuration)
        jobs.append((index, folder / observation["reopen_source"], key, observation["rebuilt"]))

    results = [{} for _ in samples]
    with ProcessPoolExecutor(max_workers=min(workers, len(jobs)), mp_context=get_context("spawn")) as pool:
        futures = [(index, key, pool.submit(compare_snapshot, path, key, rebuilt)) for index, path, key, rebuilt in jobs]
        for index, key, future in futures:
            if key in results[index]:
                raise ValueError("duplicate offline comparison identity")
            results[index][key] = future.result()
    return results
