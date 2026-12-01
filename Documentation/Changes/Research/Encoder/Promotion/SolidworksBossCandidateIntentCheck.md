# Compare a constrained SOLIDWORKS boss candidate with its intent

Use the [candidate intent checker](../../../../../re/solidworks/WriterResearch/P03CandidateIntent/CheckP03CandidateIntent.py)
to compare a generated P03 part with the neutral target in its request.
Run the checker with Kit's Python 3.14 environment from the trusted checkout.
Supply independently recorded SHA-256 digests for the request and candidate.

```text
python -I -B re/solidworks/WriterResearch/P03CandidateIntent/CheckP03CandidateIntent.py --request Request.json --request-sha256 REQUEST_SHA256 --candidate SourceOrder.SLDPRT --candidate-sha256 CANDIDATE_SHA256
```

The checker reports the full strict SDK read and compares the strict design-only
projection with the requested graph. It retains differences, unresolved
observations and reference mismatches. Exit `2` reports incomplete agreement or
an unavailable B-rep. Exit `1` reports invalid input. Exit `0` requires observed
graph agreement and a B-rep. No exit code establishes native acceptance.

The [source-order native receipt](https://github.com/TryUniCAD/Kit/blob/653e7e38e1a105aeb067cd62a7e73c6c5bf9c9c2/re/solidworks/measurements/2026/P03NativeLifecycle.json)
binds candidate `29b581feaf693b2a5e38e2f8bac70d2f3ab2b7f3f4f56be104e64701e0c0a62a`.
Revision `6666c84e81` of [PR #325](https://github.com/TryUniCAD/Kit/pull/325)
reproduced that candidate from request
`d460d8352b7e34526a5e95d451d5671454d8b30d8ef96e5adf90111d67812a49`.

Two fresh Windows Python 3.14.6 runs on the combined reader and checker
produced the same report and exited `2`. The full reader refused because it
found no readable Parasolid payload. The comparison matched 26 nodes and
reported 31 unmatched observed nodes, 65 reference differences and 189 issues.
The saved UTF-8 report had SHA-256
`e2b570c33acdc5559172b66e675fbc7e26638a920ebc98b6037465edffff5f09`.
The checker refused a wrong request digest and substituted source archive.

The exact source-order candidate has separate native depth-edit evidence and
[independent width and height lifecycle evidence](https://github.com/TryUniCAD/Kit/blob/0be0305a60a69158c356b9ba5718206172cfec7d/Documentation/Changes/Research/Workers/SolidWorks/Verification/SolidWorksConstrainedBossWidthHeightLifecycle.md).
The latter includes edited and restored saves, fresh reopens, and two healthy
controls. Held-out conversion and complete public writer admission remain open.

The subsequent [constrained geometry reader](../../../Solidworks/Inspection/Parts/SolidworksConstrainedBossGeometry.md)
decodes the candidate's full neutral solid. Two fresh intent checks on that
reader reported the same design graph differences and retained exit `2`.
The new B-rep leaves the remaining source and target graph differences open.
