# Pinned assembly replay

## A14b-PinnedAssemblyReplay

The status is checking as of 2026-12-28. This A14b regression repair belongs to jdharcourt on `feat/paired-evidence-admission-20261228-d8feb8` in [PR #943](https://github.com/TryUniCAD/Kit/pull/943).
OpenAI runs T3 Code Codex /root 01a2bdc9-7829-7ff2-82bb-496b76b4475d (gpt-6.3-astra high).
The [first](https://github.com/TryUniCAD/Kit/actions/runs/52361534769/job/161954625093) and [second](https://github.com/TryUniCAD/Kit/actions/runs/52363813156/job/161962389563) Windows candidates exceeded the 300-second process limit in `CheckNestedLink`.
The [previously accepted run](https://github.com/TryUniCAD/Kit/actions/runs/52171470973/job/161327400554) took 271.88 seconds for that case.
The repair requires byte-identical neutral output, matching receipt evidence apart from code identity, and a passing Windows merge candidate under the existing limit.
Project synchronization requires project access. No CAD resource is reserved.

## Reproduce the read

Use the [pinned research checkout](../../../../Tasks/ResearchCommandLine.md#decode-committed-inputs) and choose a new output directory for each run.

```sh
kit research --offline --root /path/to/KitPr94 solidworks \
  --asset "re/solidworks/examples/Single Turbo Dual Overhead Cam V8 - KDP - 2024/Engine Assy KF EDIT 2.SLDASM" \
  --output /tmp/KitPinnedEngine
```

Keep the document and receipt together. Check the linked source digests against the manifest before comparing the two reads.
The reader retains the unqualified research marker. The replay does not qualify assembly semantics or native acceptance.

## What changed

The original engine document contained 1,419,239 three-dimensional vectors.
The encoder now handles exact built-in integer and floating-point values before inspecting records and containers. Numeric enum subclasses still use their type tags.
The wire codec returns already lowercase ASCII field names directly and gathers inherited slots in one pass. Each lookup still reads the current class layout.

The reader replaces all [pinned paths in the document and its provenance](../../../../Gotchas/Research/Offline/PinnedAssemblyStaging.md) in one pass.
It releases obsolete copies before reconstruction. It still verifies every source, configuration and linked document, recomputes semantic hashes, validates the model and checks canonical bytes after reconstruction.
The process limit remains 300 seconds.

## Verification

At `4ace13ff688750e6d1043a3b2f04e6fb1470de09` the local engine read produced a 262,686,119-byte document with SHA-256 `01c7d1869cb505669af96431ce45c39dc09280b439e72943e526bcb9ba9acde1`.
The receipt recorded 61 linked documents and 772 mates.

At `712d63f394b77503e1658527c04c415d0ea8a284`, two local Python 3.14 reads used different staging directories, including one with accented characters, brackets and a plus sign.
The engine, cylinder head and three-mate assembly produced identical documents and receipts on both runs.
All three documents matched the original revision byte for byte. Only `sdk_revision`, `sdk_sources_sha256`, `tool_sources` and `fingerprint` changed in the receipts.
The engine kept all 62 sibling pins, 57 part links, four assembly links and 279 mesh array digests.
The two uninstrumented engine reads took 123.79 and 123.22 seconds on macOS. These timings do not establish Windows performance.

After integration with main, 19 CLI, assembly, serialization and Fusion compatibility cases passed at `c056b4fbb49cc1937dc58394dc1f69fab2a124e9`.
The Windows merge-group check remains the acceptance gate.
