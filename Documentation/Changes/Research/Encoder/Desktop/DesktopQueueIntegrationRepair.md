# Desktop batch queue integration repair

PR #466's candidate `60bbae7520fa6e11a4d1cb89dc31f92fad9cc6cc` failed after integrating main `67b81dd9fd19eef4486f3d67e381efb38a5b3d75`.

The FreeCAD adapter now accepts the independently identified fixed sketch origin when it is marked construction. Other construction helper points remain rejected. See the [fixed-origin gotcha](../../../../Gotchas/Conversion/Fusion/Sketches/FixedConstructionOrigin.md). The existing axis and formula archive round trips exercise this path; the axis guard also rejects construction changes to either movable endpoint.

The shared SOLIDWORKS start-record reader lives in its own module. Both callers import it directly, removing the CodeQL import cycle. Feature alias binding reads the enum member mapping explicitly. Receipt replay keeps its established exact mismatch diagnostic while retaining byte comparison.

Historical report seals remain unchanged. Eight ordinary SOLIDWORKS bosses must expose exactly the new default extent fields before normalization. The Fusion state must match its exact expanded-schema size and digest before comparison with the historical report seal. The [schema gotcha](../../../../Gotchas/Ci/Queue/AdditiveSchemaReportSeals.md) records the verified difference.

Verification: pinned Black formatting and targeted Pyright passed. Existing process and archive compatibility coverage remains in the merge-queue suite. Current-head CI, configured review, and a new merge-group candidate are required; this repair does not rerun or claim native CAD acceptance.

Failed jobs: [Linux archive and FreeCAD shards](https://github.com/TryUniCAD/Kit/actions/runs/47519619014), [Windows receipt binding](https://github.com/TryUniCAD/Kit/actions/runs/47519618987/job/145672921939), and [Python CodeQL](https://github.com/TryUniCAD/Kit/actions/runs/47519619014/job/145672828051).

Policy follow-up: the new source, seal comparison, and gotcha use focused subdirectories to retain the 32-file directory limit. The seal comparison identifiers follow the enforced length limits.

## Second candidate

Candidate `f045d3207cde3d7d4983ea8207f25b16b71597a6` exposed additional historical report checks and construction-flag readback. The comparison helper now removes fields outside assertions and explicitly validates their default values and control counts. Both ordinary boss report seals remain exact, including eleven P04 captures.

The research-only vocabulary comparison checks each of the seven API attribute class declarations against the current typed vocabulary before removing them from a copy of the two historical profile catalogues. Complete current typed-state transport, model equality, original native-part bytes, and regenerated archive readback remain enforced. The resulting P03 constrained, P04 cut-state, signed-state, and strict radial reports reproduce their original seals. Production decoding keeps the expanded vocabulary.

Independent FreeCAD sketch readback compares construction flags against the original entity. The ring-guard regression toggles the original flag so it still tests a real metadata change after origins became construction geometry. These archive and guard cases remain in the full merge-queue suite. CodeQL and complete candidate acceptance must run again.

## Windows memory boundary scheduling

Candidate `9efa1a851787656e5b6037232d80db1b75ff3e66` passed the earlier failure points and failed the Windows memory-boundary case: its three-second fixture lease expired before the observed memory stop. The memory case now requests a thirty-second lease within its existing sixty-second execution timeout. Its one-MiB memory cap, one attempt, exact memory-stop reason, observed peak comparison and owned-process exit assertion are unchanged. This isolates memory enforcement from an unrelated lease-expiry race; fresh Windows candidate acceptance is still required.

The full Fusion corpus check also records the 18 exact, hash-bound
[Move/Scale diagnostic transitions](../../../Ci/Testing/Refusals/CorpusDiagnosticTransitions.md)
from the newer reader, retaining historical outcomes and partial qualification.

Desktop verification identifies fresh owned processes by distinct session nonces
and confirmed nonoverlapping lifetimes, allowing Windows to reuse an exited
process's numeric PID. The ledger, recovery controls and partial desktop batch
checks use the same rule. Attachments, source hashes, exit proofs, healthy stock
controls and same-build requirements remain mandatory. Native PID reuse is not
claimed as locally reproduced; fresh queue and reviewer verification are pending.
