# Rectangle semantics handoff

The production change is stable: `Core/Adapter.py` adds exactly one import and one `ProjectRectBody` call after `ProjectSoloDoc`; new `Core/RectangleOnly/BodyRoster.py` owns admission. `OrdinaryRead.py`, `IsEmptyStream`, the delta state byte and the eight prior cut source/test paths are unchanged by this child task.

The final frozen reader is `/private/tmp/KitSwRectangleFinalReader20261204`, accepted full `448a1ee69` revision plus two reviewed source files. The [source/data receipt](Evidence/SourcePins.json) seals 3,721 reader/data files and the research dependency closure. The API capture revision remains `c002199a9bd492c77eb3392940468f92bf7cc7a4`.

- Adapter SHA-256: `99f9603a1c7ec1851de19a2b24690df1d078fdc050e35632a6709598dcb7b906`
- BodyRoster SHA-256: `78c1a2e5d9d663d0211fd6bf10d56ee5179fb10aecf9b48230b04de2b8c9b314`
- Final 12-file report SHA-256: `267570950b9b8eb656c349e5bce29a3b271f1d227c1d69be54674619dca68e12`
- Source/data pins SHA-256: `99dcb972fabef80ca0aa7f97e445fd9a1d7366bb3f614d461d4b5ac81db1e195`
- Process checks SHA-256: `4f6a0b024685356fc95d2299888e5c63a2468a8e3d52231e0c2dc24c43020ddf`

All 684 comparisons agree, including 24 exact SI owners and all 84 saved constraint/operand mappings. Both read modes now report zero bodies for all twelve standalone sources. Four inferred loop seams remain distinct from seven native constraints. The actual constraint Jacobian has rank 16/16 and agrees with the API's fully-defined state; the public schema is unchanged.

The baseline exposes eight synthetic bodies in each read mode: 16 mismatches. Repaired source preserves native payloads and original source bytes with an explicit unqualified notice. Actual solids, extra history and unrecognized modeling owners block admission. Truncated/malformed data keeps its previous fallback/refusal.

Seventy-two public archive checks pass. Pyright reports zero diagnostics across all six changed source/test paths. Strict targeted Mypy passes all six with imported dependency diagnostics excluded by `--follow-imports=silent`. Steering passes the new five paths and checks the Adapter separately; the accepted baseline Adapter also passes, with no hidden new declaration debt. Black passes all changed code. Maintained Markdown uses pinned Prettier 3.8.1. Exact source/test hashes and public command are in [LocalChecks.json](Evidence/LocalChecks.json).

Root independent native-corpus command:

```sh
.venv/bin/python re/CadCampaign20261204/SolidWorksRectangleSemantics/Verify.py \
  --reader-root /private/tmp/KitSwRectangleFinalReader20261204 \
  --evidence-root /private/tmp/KitSwResume20261204 \
  --pins re/CadCampaign20261204/SolidWorksRectangleSemantics/Evidence/SourcePins.json \
  --output /private/tmp/UnusedRectangleRootVerification
```

Full public compatibility command:

```sh
.venv/bin/python -m pytest -q \
  tests/Convert/Integration/Solidworks/RectangleHistory \
  tests/Research/Archives/SolidWorksBoundaryTests.py::TestBodyCounts \
  tests/Research/Archives/SolidWorksBoundaryTests.py::TestPartGuard \
  tests/Convert/Solidworks/Core/CircleOnly
```

Full process command:

```sh
.venv/bin/python re/CadCampaign20261204/SolidWorksRectangleSemantics/ProcessChecks.py \
  --reader-root /private/tmp/KitSwRectangleFinalReader20261204 \
  --evidence-root /private/tmp/KitSwResume20261204 \
  --pins re/CadCampaign20261204/SolidWorksRectangleSemantics/Evidence/SourcePins.json \
  --output /private/tmp/UnusedRectangleRootProcesses
```

No native job, private CAD publication, vendor artifact, commit, push, PR or planning mutation occurred. Complete feature decoding and native generated-output acceptance remain unqualified; completed campaign features remain zero. Root retains project/evidence synchronization and the delivery decision.
