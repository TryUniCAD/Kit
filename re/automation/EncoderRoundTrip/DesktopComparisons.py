from collections import deque
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from dataclasses import dataclass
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
    from convert.adapters.solidworks.Container.SldprtFormat import SldprtFormat
    from interchange.document.Models.DocumentError import DocumentError

    digest, _, _, configuration, _ = key
    payload = ReadBytes(path)
    if hashlib.sha256(payload).hexdigest() != digest:
        raise ValueError("offline comparison snapshot differs from its native input pin")
    try:
        document = open_document(
            payload,
            source_format="solidworks.sldprt",
            configuration=configuration,
            strict=True,
            include_brep=True,
            include_tessellation=False,
        )
    except (SldprtFormat, DocumentError) as error:
        return ComparisonInputRejected(f"{type(error).__name__}: {error}"[:2048])
    neutral_sha256 = hashlib.sha256(document.to_json(indent=None).encode()).hexdigest()
    return neutral_sha256, CompareDocument(document, rebuilt, "solidworks")


@dataclass(frozen=True)
class ComparisonInputRejected:
    reason: str


class ComparisonQueue:
    def __init__(self, samples, workers, capacity=None):
        self.samples = samples
        self.workers = workers
        self.capacity = capacity
        self.pending = deque()
        self.running = {}
        self.results = [{} for _ in samples]

    def __enter__(self):
        self.pool = ProcessPoolExecutor(max_workers=self.workers, mp_context=get_context("spawn"))
        return self

    def __exit__(self, *_):
        self.pool.shutdown(cancel_futures=True)

    def submit(self, index, folder, observation, original):
        sample = self.samples[index]
        if sample.get("neutral_path") is not None:
            return
        digest = sample["sha256"] if original else observation["source_sha256"]
        source = observation["editor_source"] if original else observation["reopen_source"]
        key = observation_key(digest, observation, sample.get("configuration"))
        if key in self.results[index]:
            raise ValueError("duplicate offline comparison identity")
        self.results[index][key] = None
        self.pending.append((index, key, folder / source, observation["rebuilt"]))

    def advance(self):
        for future in [job for job in self.running if job.done()]:
            index, key = self.running.pop(future)
            self.results[index][key] = future.result()
        if not self.pending:
            return
        limit = self.workers
        if self.capacity is not None:
            limit = self.capacity(min(self.workers, len(self.pending) + len(self.running)))
            if not 1 <= limit <= self.workers:
                raise ValueError("invalid offline resource admission width")
        for _ in range(min(len(self.pending), limit - len(self.running))):
            index, key, path, rebuilt = self.pending.popleft()
            future = self.pool.submit(compare_snapshot, path, key, rebuilt)
            self.running[future] = index, key

    def finish(self):
        while self.pending or self.running:
            self.advance()
            if self.running:
                wait(self.running, return_when=FIRST_COMPLETED)
        return self.results
