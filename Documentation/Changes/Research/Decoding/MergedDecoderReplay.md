# Replay pinned parts with the merged decoder

## Purpose

The first offline replay preceded the merged SOLIDWORKS semantic repair.
This follow-up decodes the same 57 SOLIDWORKS and 22 Fusion inputs with SDK `8c1b6e8c5aee5a0190730d8507cdb34f1739e17b`.
Exact source pins and the original SDK baseline remain separate.

## Workflow

Use the existing offline deterministic research CLI with four workers and eight batches.
The ten-file timing check completed first.
Documents retain their unqualified research marker and separate receipts.
The research package records independent audits, baseline comparisons and actual decoded data.

## Limits

This replay adds no decoder rule, writer or production qualification.
Holdouts are verification-only.
No CAD application, API or SSH call runs in this scope.
Full feature semantics and native acceptance remain open.

## Progress and verification

Task `Replay20261204` completed its bounded decode, verification and comparison exit, with jdharcourt retained as owner. PR CI and configured review are separate delivery gates.
The ten-file strict preflight passed on all ten inputs in 21.911 seconds, including input checks, model validation, JSON reconstruction and durable output.
The concurrent format batches took 11.669 seconds for SOLIDWORKS and 21.885 seconds for Fusion.
All 79 outputs passed independent pin, provenance, fingerprint, neutral hash, typed reconstruction and recomputed evidence checks. All 79 document JSON files and unresolved inventories match the original baseline exactly. The full replay took 102.808 seconds with four workers and eight batches; all ten benchmark documents match the larger run. No new semantic output or rule is claimed.

See the [research package](../../../../re/MergedDecoderReplay20261204/README.md), [results](../../../../re/MergedDecoderReplay20261204/Result.json), [decoded archive](../../../../re/MergedDecoderReplay20261204/DecodedDocuments.tar.zst) and [timing report](../../../../re/MergedDecoderReplay20261204/Benchmark/Report.md).

No new format gotcha was found. Existing qualification-marker, source-coverage and planning-input limits remain applicable.

Delivery is [PR #465](https://github.com/TryUniCAD/Kit/pull/465), with the decoded archive attached.

## Delivery integration

Conflict repair integrates main `d3430fa4d61ada0138ab85e0177536bb576bec3a`, preserves both dated PR snapshot histories and regenerates the combined planning views. The [resolution record](../../../../re/MergedDecoderReplay20261204/ConflictResolution.json) binds the unchanged decoded archive. Tested decoder revision and measurements remain unchanged; this replay does not measure the subsequently merged resident-reader workflow. The repaired publication receives fresh current-head CI and configured review.

A second planning-only repair integrates main `2fa6359ee45503036edca9e45bc1b53b56ed593f` after PR #463. Both prior audit histories remain intact; the [second resolution](../../../../re/MergedDecoderReplay20261204/ConflictResolution02.json) records five new observation pairs, all 133 retained records and the unchanged decoded archive. Fresh repaired-head CI and configured review remain required.
