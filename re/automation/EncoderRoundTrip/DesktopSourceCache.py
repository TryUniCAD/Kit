import hashlib
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from NativeAcceptance.Records import ReadBytes, WriteJson
from SolidworksReader import reader_state, write_private


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


class SourceDecodeCache:
    def __init__(self, reader, source, relative, configuration=None):
        self.reader = reader
        self.source = Path(source).resolve(strict=True)
        self.relative = relative
        self.process = reader.process
        self.reader_pid = reader.reader_pid
        if self.process is None or reader.manifest is None or reader.inference_root is not None:
            raise ValueError("cached source decoding requires an owned resident reader with a pinned corpus")
        self.manifest = Path(reader.manifest).resolve(strict=True)
        raw_manifest = ReadBytes(self.manifest, 32 * 1024 * 1024)
        corpus = json.loads(raw_manifest)
        (self.asset,) = [item for item in corpus["assets"] if item["path"] == relative]
        self.binding = {
            "corpus_revision": corpus["source_revision"], "manifest_sha256": sha256(raw_manifest),
            "sdk_revision": reader.ready["sdk_revision"], "sdk_sources_sha256": reader.ready["sdk_sources_sha256"],
            "options": {"configuration": configuration, "strict": True, "include_brep": True, "include_tessellation": True},
            "source": self.asset,
        }
        self.cached_files = None
        self.origin = None
        self.check_input()

    def check_input(self):
        if (
            self.reader.process is not self.process or self.process.poll() is not None
            or self.reader.reader_pid != self.reader_pid or self.reader.ready.get("pid") != self.reader_pid
            or self.reader.ready.get("status") != "ready" or self.reader.ready.get("reader_initializations") != 1
            or self.reader.ready.get("sdk_revision") != self.binding["sdk_revision"]
            or self.reader.ready.get("sdk_sources_sha256") != self.binding["sdk_sources_sha256"]
        ):
            raise ValueError("cached source decode is bound to another or stopped reader session")
        if (Path(self.reader.manifest).resolve(strict=True) != self.manifest
                or sha256(ReadBytes(self.manifest, 32 * 1024 * 1024)) != self.binding["manifest_sha256"]
                or sha256(ReadBytes(self.source)) != self.asset["sha256"]):
            raise ValueError("cached source decode source bytes or corpus manifest drifted")

    def retain(self, output, result, trial):
        document = ReadBytes(output / "document.json")
        receipt_bytes = ReadBytes(output / "receipt.json", 32 * 1024 * 1024)
        receipt = json.loads(receipt_bytes)
        identification = {**self.binding, **{key: receipt[key] for key in ("tool_sources", "python", "receipt_version")}}
        neutral = sha256(document)
        source_record = json.loads(document)["source"]
        if (
            any(receipt.get(key) != value for key, value in self.binding.items())
            or result["fingerprint"] != receipt["fingerprint"] or fingerprint(identification) != receipt["fingerprint"]
            or result["neutral_sha256"] != neutral or receipt["neutral_sha256"] != neutral
            or source_record["sha256"] != self.asset["sha256"] or source_record["format_id"] != "solidworks.sldprt"
        ):
            raise ValueError("reader output does not bind the exact source, configuration and SDK")
        self.cached_files = (("document.json", document), ("receipt.json", receipt_bytes))
        self.tools = receipt["tool_sources"]
        self.origin = {
            "origin_trial": trial, "reader_pid": self.reader_pid, "reader_fingerprint": receipt["fingerprint"],
            "sdk_revision": self.binding["sdk_revision"], "sdk_sources_sha256": self.binding["sdk_sources_sha256"],
            "manifest_sha256": self.binding["manifest_sha256"], "source_sha256": self.asset["sha256"],
            "configuration": self.binding["options"]["configuration"], "neutral_sha256": neutral,
            "reader_receipt_sha256": sha256(receipt_bytes),
        }

    def materialize(self, output):
        if output.exists() or output.is_symlink():
            raise ValueError("cached reader output already exists")
        with TemporaryDirectory(prefix=".reader-cache-", dir=output.parent) as temp:
            staged = Path(temp) / "Decoded"
            staged.mkdir()
            for name, payload in self.cached_files:
                write_private(staged / name, payload)
            os.rename(staged, output)

    def decode_trials(self, reader, source, relative, trials):
        if reader is not self.reader or Path(source).resolve(strict=True) != self.source or relative != self.relative:
            raise ValueError("cached source decode request differs from the campaign source")
        self.check_input()
        decode_seconds = 0.0
        decoded = hits = 0
        for row in trials:
            directory = Path(row["output"])
            output = directory / "Decoded"
            if self.cached_files is None:
                started = monotonic()
                result = self.reader.decode([relative], output, configuration=self.binding["options"]["configuration"], batch=False)
                decode_seconds += monotonic() - started
                self.retain(output, result, row["trial"])
                decoded += 1
                mode = "fresh_decode"
            else:
                self.materialize(output)
                hits += 1
                mode = "campaign_decode_reuse"
            WriteJson(directory / "DecodeReuse.json", {"mode": mode, "trial": row["trial"], **self.origin})
        if hits:
            sources, tools, revision = reader_state(reader.root, resident=True)
            if (fingerprint(sources), tools, revision) != (
                self.binding["sdk_sources_sha256"], self.tools, self.binding["sdk_revision"],
            ):
                raise ValueError("resident SDK or reader source changed before cached decode reuse completed")
        self.check_input()
        return {"reader_decodes": decoded, "reader_cache_hits": hits, "reader_decode_seconds": decode_seconds}
