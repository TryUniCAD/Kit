# Inspect frozen rule verification prerequisites

Run the independent rule CLI against an existing, trusted standalone copy of
the evidence store. Supply the baseline digest from the freeze and the
expected SHA-256 of the completed cohort snapshot.

```sh
python -B IndependentRules.py STORE_COPY --output READINESS.json readiness BASELINE SNAPSHOT.json --snapshot-sha256 SHA256 --immutable-copy
```

Use a new report path outside the supplied store. The flag attests that the
copy has no writers. The command accepts a regular rollback-mode
`STORE_COPY/Exposure.sqlite3` with no SQLite sidecars. See the
[standalone copy procedure](../../../../../Gotchas/Research/Automation/StandaloneExposureStoreCopy.md).

The command recomputes the frozen baseline digest and checks that every
active worker's training rows match its frozen inventory. It reports frozen
worker holds and stored slot refusals. It checks the snapshot's exact bytes,
baseline, completed cohort metadata, and declared plan and result hashes.
Two declared verified cases are a minimum for the later verifier. These
counts give no assurance about any individual slot.

Matching cohort paths let the command compare snapshot declarations with
the frozen plan and result pins. Supply `--pin-observations HASHES.json` to
compare additional observations. Use a JSON object whose keys are frozen
absolute path strings and whose values are lowercase SHA-256 values from an
independent, authorized record. The report states how many pins it compared
from each source. All path strings inside inputs remain comparison keys.
The command reads the SQLite copy and the supplied metadata files. It does
not open the files named by that metadata.

Exit `0` means the supplied metadata checks completed. Exit `3` publishes
a held report with the prerequisites that failed. Eligibility,
authorization, and native acceptance remain `not_established` in both
reports. Independent verification still requires current frozen files,
registry and manifest rosters, authenticated controller evidence, eligible
disjoint cases, and owner authorization. The
[verification guide](DisjointRuleValidation.md) describes the separate gate.

Run this diagnostic from a separate checkout when inspecting an existing
freeze. A frozen gate can pin the original `IndependentRules.py`.
Changing that file in its pinned checkout invalidates the previous byte pin.

## Verification

Eighteen synthetic CLI processes exercised the patch against
`b45bea1c382d0eb81a13fbf5e8fc1e056f5a1d60` on Windows with Python 3.14.6.
The smoke detected missing and reassigned training rows, changed frozen and
snapshot pins, incomplete return metadata, a persisted refusal, and unsafe
SQLite copy layouts. The smoke completed with guards against opening named case paths or
starting other programs. The fixture files remained byte-identical.
