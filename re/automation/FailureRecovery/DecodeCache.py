# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
from hashlib import sha256
from pathlib import Path
import json
from re import sub, search
from time import monotonic

from FailureRecovery.CompareDocument import CompareDocument
from FailureRecovery.Fingerprints import SourceFingerprint
from FailureRecovery.PublicDocument import PublicDocument
from FailureRecovery.Store import PutBytes
from Records import digest


class DecodeCache:
    def __init__(self, root, store=None, application=None):
        if application is not None:
            from convert.api.ApiContext import GetRegistry

            Format, Module, Reader = {
                "solidworks": (
                    "solidworks.sldprt",
                    "convert.adapters.solidworks.Core.Adapter",
                    "SldprtAdapter",
                ),
                "fusion": (
                    "fusion.f3d",
                    "convert.adapters.Fusion.Adapter",
                    "FusionReader",
                ),
            }[application]
            Selected = type(GetRegistry().GetReader(Format))
            if (Selected.__module__, Selected.__name__) != (Module, Reader):
                raise ValueError("unexpected reader for scoped cache")
        self.application = application
        self.root = Path(root)
        self.store = store
        self.document = SourceFingerprint(
            self.root, "public_decode_document", application
        )
        self.evidence = SourceFingerprint(self.root, "research_evidence")
        self.stats = {
            "available": store is not None,
            "unavailable_reason": (
                None
                if store is not None
                else "supervisor did not supply a co-located authenticated cache store"
            ),
            "public_decode_document": {"hits": 0, "misses": 0},
            "research_evidence": {"hits": 0, "misses": 0},
            "comparison_provenance": [],
            "seconds": 0.0,
            "saved_compute_seconds": 0.0,
            "source_pins": {
                stage: {
                    "revision": revision["source_sha256"],
                    "manifest_sha256": (
                        None
                        if store is None
                        else PutBytes(
                            store.objects,
                            json.dumps(
                                revision, sort_keys=True, ensure_ascii=False
                            ).encode("utf-8"),
                        )
                    ),
                }
                for stage, revision in (
                    ("public_decode_document", self.document),
                    ("research_evidence", self.evidence),
                )
            },
        }

    def stage(self, stage, revision, source, options, execute):
        key = digest(
            {
                "schema": 1,
                "stage": stage,
                "revision": revision["source_sha256"],
                "runtime": revision["runtime"],
                "input": source,
                "options": options,
            }
        )
        record = None if self.store is None else self.store.get(key)
        if stage == "research_evidence":
            self.stats["comparison_provenance"].append(
                {
                    "input_sha256": source,
                    "executed_decoder": (
                        record["decoder_revision"]
                        if record is not None
                        else self.document["source_sha256"]
                    ),
                    "validated_decoder": self.document["source_sha256"],
                    "reused": record is not None,
                }
            )
        if record is not None:
            self.stats[stage]["hits"] += 1
            self.stats["saved_compute_seconds"] += record["compute_seconds"]
            return record["payload"], record["compute_seconds"], True
        self.stats[stage]["misses"] += 1
        started = monotonic()
        payload = execute()
        seconds = monotonic() - started
        if (
            self.store is not None
            and payload.get("cacheable", True)
            and len(json.dumps(payload, ensure_ascii=False).encode("utf-8")) < 900000
        ):
            self.store.put(
                key,
                stage,
                revision["source_sha256"],
                source,
                {
                    "payload": payload,
                    "compute_seconds": seconds,
                    "decoder_revision": self.document["source_sha256"],
                },
            )
        return payload, seconds, False

    def decode(self, content, application, name, evidence, identity):
        started = monotonic()
        if self.application is not None and application != self.application:
            raise ValueError("reader differs from cache scope")
        pin = sha256(content).hexdigest()

        def decode():
            report, neutral = PublicDocument(content, application)
            return {
                "document": report,
                "neutral": neutral,
                "cacheable": report["deterministic"] and report["status"] == "parsed",
            }

        document, document_seconds, document_hit = self.stage(
            "public_decode_document",
            self.document,
            pin,
            {
                "application": application,
                "strict": application == "solidworks",
                "include_brep": False,
                "include_tessellation": False,
            },
            decode,
        )

        Receipt = document["document"]
        if (
            Receipt["status"] == "parsed"
            and sha256(document["neutral"].encode()).hexdigest()
            != Receipt["neutral_sha256"]
        ):
            raise ValueError("neutral bytes differ from decode receipt")

        def compare():
            return {
                "report": CompareDocument(
                    content, document["document"], document["neutral"], evidence
                ),
                "cacheable": document["cacheable"],
            }

        compared, evidence_seconds, evidence_hit = self.stage(
            "research_evidence",
            self.evidence,
            pin,
            {
                "application": application,
                "document": digest(Receipt),
                "native_evidence": digest(evidence),
            },
            compare,
        )
        report = {"file": name, **compared["report"]}
        if report["source_sha256"] != pin or report.get(
            "neutral_sha256"
        ) != Receipt.get("neutral_sha256"):
            raise ValueError("comparison belongs to another document")
        if self.store is not None and report["status"] != "read":
            reasons = [entry["reason"] for entry in report.get("unresolved", [])] or [
                report.get("reason", "unresolved decode")
            ]
            clusters = []
            normalized = sorted(
                {
                    sub(r"\b(?:0x[0-9a-fA-F]+|\d+(?:\.\d+)?)\b", "<number>", reason)
                    for reason in reasons
                }
            )
            for reason in normalized:
                native = search(r"\bval_[A-Za-z0-9_]+\b", reason)
                signature = {
                    "stage": (
                        "research_evidence"
                        if document["document"]["status"] == "parsed"
                        else "public_decode_document"
                    ),
                    "error": reason,
                    "native_code": None if native is None else native.group(),
                    "feature_family": (evidence or {}).get(
                        "feature_family", "not_recorded"
                    ),
                    "validator_revision": (
                        digest([self.document, self.evidence])
                        if document["document"]["status"] == "parsed"
                        else digest(self.document)
                    ),
                    "provenance": (
                        "semantic_unresolved"
                        if report.get("deterministic")
                        else "unknown"
                    ),
                }
                clusters.append(
                    self.store.occurrence(
                        signature,
                        identity,
                        content,
                        report,
                        (
                            (0 if document_hit else document_seconds)
                            + (0 if evidence_hit else evidence_seconds)
                        )
                        / len(normalized),
                        (
                            (document_seconds if document_hit else 0)
                            + (evidence_seconds if evidence_hit else 0)
                        )
                        / len(normalized),
                    )
                )
            report["failure_clusters"] = clusters
        self.stats["seconds"] += monotonic() - started
        return report, document["neutral"]

    def check(self):
        for stage, expected in (
            ("public_decode_document", self.document),
            ("research_evidence", self.evidence),
        ):
            if SourceFingerprint(self.root, stage, self.application) != expected:
                raise ValueError(
                    "decoder source/specification changed during cached execution"
                )
