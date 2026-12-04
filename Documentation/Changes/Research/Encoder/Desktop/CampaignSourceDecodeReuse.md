# Reusing a pinned source decode within one desktop campaign

The desktop reader/writer can reuse the decoded document for trials that start from the exact same part. `--source-cache on` enables reuse within the resident reader session. Use `--source-cache off` to time a separate decode request for every trial. Both modes use the same native authoring, editing, geometry measurements and fresh reopen checks.

The first trial records a genuine reader decode. The cache holds immutable document and reader receipt bytes. Its identity includes the source hash, corpus manifest, SDK revision and source fingerprint, reader tooling and decode options. Each hit creates independent trial files and writes a separate `DecodeReuse.json` with its origin. Wave timing reports distinguish actual reader requests, cache hits, reader service time and total preparation wall time.

In the 24-trial uncached baseline, the 24 source documents and reader receipts were byte-identical across trials. All 96 native original files and all 96 saved edits had distinct SHA-256 hashes. The native observations and candidate-specific receipts therefore remain independent. A retained-source smoke check produced identical reader output after altering an earlier trial’s private copy. Changing the corpus manifest invalidated reuse.

The verification worker checks each trial’s manifest, regenerates its two candidates once, and binds each native receipt to the corresponding candidate. Previously each receipt triggered both regenerations. Tampering with the edited receipt prevented publication of both roles. Existing single-role attachment commands retain their independent validation path.
