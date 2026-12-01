# Budget sized review completion

## Behavior and configuration

Reference-style evidence links retain the acceptance classification of their
usage lines, including collapsed and shortcut forms and normalized labels.
Classification also retains the surrounding paragraph and preceding section
heading or colon-ended label, including across blank lines.
Missing required targets block scoped approval independently of a clean model
verdict. The new process cases await native queue execution.
Required reference-style usages without definitions also count as missing
evidence, even when no destination appears in the link inventory.
Omitted or truncated data, configuration and documentation changes block
approval regardless of filename keywords. Exact trusted generated views and
complete supplied planning inputs remain covered by their separate proofs;
ordinary source-code excerpts can still have an explicitly declared scope.

Credential token acquisition and persistence have separate two-minute step limits.
An admitted review that fails or is cancelled recovers its input independently of
the failed job's outputs and publishes a visible failure comment and native check.
If the input artifact is unavailable, the completion job reauthorizes the original
mention and posts a failure comment without claiming a reviewed revision.
The existing notification process fixture also covers runtime failure and retry
deduplication; its execution remains pending native queue acceptance.

The owner authorized an explicitly scoped, diff-focused review on 2026-11-30. Trusted `ReviewBot.json` now selects `ReviewMode: adaptive-diff`, a 120-cent per-run allowance and the existing 4000-cent shared daily allowance. The 20-cent target, parallel account execution and serialized live reservations remain in place.

The host selects immutable diff excerpts using path-based risk and a byte allowance derived from the configured budget. Authentication, token, permission, security, workflow and migration paths receive priority. At 120 cents the selected diff packet is at most 36000 encoded bytes; the complete model prompt is bounded at 1000000 bytes. Excerpts can end before a full file or hunk, and some files can be outside scope. The immutable manifest records the exact selected excerpts and file counts. The prompt carries the trusted policy snapshots once alongside a compact review rubric.

The scoped runtime makes one assessment pass with source-exploration tools disabled. It does not repeat a large session to chase whole-file receipts. Immutable manifest, scope and actual prompt hashes bind delivery; mismatched or altered scope and prompt evidence is rejected before publication. The full-source path and its gap-free receipt validator remain available when the trusted registry does not select adaptive mode.

A completed scoped model assessment can approve when the score, findings, revision, identity, mergeability and other approval gates qualify. The published review explicitly states its selected-file count and partial excerpt limitations. It does not claim exhaustive whole-file coverage or absence of bugs. CI, security scans, native CAD acceptance and merge-group acceptance remain independent gates.

If the hard spending guard interrupts the scoped process after a valid report is available, that report and its blocking findings are retained. If no reliable report exists, the host emits a completed nonapproving outcome with score 3 and an explicit unavailable semantic verdict. It does not fabricate an approval. Provider, authentication, malformed-output, timeout and integrity failures remain real errors. A budget-sized assessment can finish and approve; no fixed budget or implementation can guarantee every PR is correct or every external provider request succeeds.

The limit is an API-equivalent accounting estimate, not a guarantee about external billing. Live observations can arrive after a provider request has consumed tokens. The shared ledger conservatively retains reservations when usage is incomplete. The change becomes effective only after trusted deployment.

## Public product research

[Greptile review tiers](https://www.greptile.com/docs/code-review/review-tiers) vary depth and credits with size, risk and complexity. Its documented tiers cost one, three or ten credits; the page does not disclose its internal token allocation or promise exhaustive fixed-cost coverage.

[Devin Review](https://docs.devin.ai/work-with-devin/devin-review) documents adjustable effort, incremental follow-up and automatic-review spending limits. A reached limit pauses future automatic reviews; manual review remains available. It distinguishes diff-only analysis from a completed security review. These are precedents for adjustable depth and explicit limits, not guarantees of exhaustive assessment within one allowance.

## Verification and limits

The prior source-page repair reduced round trips but did not eliminate stops. PR 405 run `46505710972` recorded 25 on-demand reads totaling 646700 bytes and 15154688 cached input tokens, stopping during its second attempt. This repair removes that iterative source-reading path for scoped reviews. Hosted cost and semantic-quality measurements are pending; no measured new cost reduction is claimed yet.

The new process fixture uses a real temporary Git repository and the production collector, prompt builder, immutable delivery validator, runtime and report validator. It covers risk priority, bounded partial excerpts, prompt and scope tampering, completed scoped output, forced spending interruption without approval, and retention of an existing blocking finding. The transport fixture does not use a live model account. Existing reservation process cases now exercise the final 120-cent daily slot and idempotent settlement. These cases run through the existing complete native queue suite; execution results remain pending.

Task `ReviewerBudgetCompletion` is assigned to jdharcourt on `fix/review-budget-completion-20261130`. Native project synchronization remains unavailable without `read:project`. [Budget interruption gotcha](../../../Gotchas/Review/Runtime/BudgetStopIsNotVerdict.md).

Static verification at implementation revision `1b1841cf7167a5fbaa537a1cd8c97d52f23a6095`: Black and Prettier passed, scoped Pyright reported zero diagnostics, Python steering passed all eleven changed Python files, Node syntax checks passed, and planning reconstruction freshness passed. Process fixtures remain pending remote execution. Delivery: [PR 432](https://github.com/TryUniCAD/Kit/pull/432).

## Approval evidence boundaries

A completed scoped assessment does not override unavailable required-source or generated-output evidence. Unverified large generated planning views block approval. Reconstructed views also require their changed inputs to fit as full before-and-after snapshots in the delivered packet; truncated or unselected inputs block approval. The host checks these conditions independently of the model verdict.

Header-only diff prefixes are excluded from selected-file counts. A packet with no changed content remains nonapproving. The full PR description is supplied when its JSON-encoded representation fits 20,000 bytes, including requirements beyond the former 2,000-character excerpt. Larger descriptions are explicitly marked incomplete and block approval while the scoped assessment still completes.

Regression process cases exercise the real Git collector, Python bundle builder, prompt builder and evidence validator for a long changed line, unavailable submodule source, unverified generated output, late description requirements and an oversized description. These additions are assigned to the existing complete merge-queue suite; they have not been executed locally.

Scoped packets now include the same six immutable trusted policy snapshots used by the full-source prompt, with blob identities, byte counts and SHA-256 checked before delivery. Policy content has a separate 200,000-byte allowance; missing or oversized snapshots keep the assessment nonapproving. The complete prompt is bounded at 1,000,000 bytes, retaining the separate 36,000-byte diff selection and $1.20 spending cap. Scoped approval also requires the current target to equal the reviewed merge base. An advanced target produces an explicit nonapproving assessment until integration supplies current context. Process cases check trusted policy delivery and the advanced-target guard; native queue execution remains pending.

Excluded changed native CAD artifacts, binary sources and acceptance/evidence/receipt files now independently block scoped approval, even when other text excerpts were assessed. Their paths appear in the immutable packet's material_excluded inventory. The review still completes, explicitly without approval or native-qualification claims. Added real bundle-to-approval process cases for a binary native artifact plus selected text and an excluded acceptance record plus selected text; native queue execution remains pending.

Scoped collection validates patch bytes as UTF-8 before decoding any excerpt and checks full reconstruction-input snapshots before decoding them. NUL-free legacy text that Git emits as a textual patch is excluded rather than aborting preparation. The immutable material-exclusion inventory blocks approval and lets remaining text produce a completed nonapproving assessment. Added real Git/bundle/approval process cases for Windows-1252 bytes alongside valid text and for valid multibyte UTF-8. These process cases remain pending native queue execution.

Binary source classifications now block approval independently of selected-patch completeness. A valid UTF-8 hunk cannot qualify a source whose unchanged bytes are legacy-encoded or binary. The real Git process fixture changes an ASCII line in a forced-text file with Windows-1252 bytes outside its diff context, verifies the full patch was selected, and still requires the material-exclusion inventory and native approval decision to prevent approval. Native queue execution remains pending.

Material-path classification checks both destination and previous names for renamed files. Renaming a native artifact or acceptance record to a neutral name does not remove its evidence classification. The real Git process fixture renames an acceptance record to Notes.txt, supplies another selected text change, and requires the excluded-material inventory and native decision to remain nonapproving. Native queue execution remains pending.

Git patch output exceeding the existing 128 MiB process buffer is now recorded in unavailable_diffs and excluded material, rather than aborting preparation. The remaining assessment can complete, but both host eligibility and delivery validation prevent approval. Unexpected Git errors still fail explicitly. Added a real Git/bundle/approval process case with a text addition larger than the buffer alongside selected text; native queue execution remains pending.

Adaptive review now treats every generated planning view without exact trusted reconstruction as unverified, independently of byte size. The full-source path retains its existing complete-source behavior for smaller views. A real Git/bundle/approval case changes the generator and a Tasks.md below 160,000 bytes, verifying that a partial excerpt cannot qualify for approval. The process harness recreates ReviewInput after the evidence cases clean it up, so its following collector can reach prompt, tamper and runtime verification. Native queue execution remains pending.

The model packet now copies only immutable revision, repository, PR and policy identity fields from snapshot evidence. It does not duplicate the snapshot's full body or title; the description uses its existing explicit allowance and incomplete flag. The original full snapshot remains available to trusted host revision/publication checks. A real bundle/prompt/approval case uses a 65,000-character multibyte description in both snapshot evidence and PR metadata with a substantial trusted policy prefix, verifies bounded prompt delivery and a nonapproving result, and passes its input through stdin to avoid platform argument limits. Native queue execution remains pending.

The description allowance counts JSON-encoded bytes, including escaped characters. A short raw string with expensive escaping is explicitly marked incomplete instead of overrunning its prompt allocation. The process fixture includes that encoding boundary.

## Planning inputs and referenced evidence

Full changed planning inputs have a separate 512,000-byte encoded allowance, independent of the 36,000-byte diff allowance and its per-file shares. Both immutable versions are supplied without truncation and integrity-checked against the bundle. This permits ordinary planning inputs larger than 80,000 bytes per version to qualify after exact trusted reconstruction. Inputs that do not fit remain explicitly missing and nonapproving. A complete planning-input assessment can qualify even when the ordinary patch is header-only. The total prompt limit is 1,000,000 bytes; the $1.20 spending cap, $40 shared pool and single-pass runtime remain unchanged.

Description references receive a separate 64,000-byte encoded allowance. Tracked relative paths and supported same-repository immutable GitHub blob links are resolved to bundle snapshots, not fetched or executed. Both inline and reference-style Markdown links are inventoried. Required acceptance/evidence references that are missing, external, non-text or too large block approval. The model also checks whether any unsupported reference is necessary for the claimed delivery and must return a nonapproving scope verdict when it is.

Added process cases for unchanged tracked receipts, missing/external/oversized evidence and ordinary planning inputs exceeding the old packet cap. The planning case uses a real isolated Git repository, an unchanged trusted fixture generator, exact before/after reconstruction, full source delivery and the native eligibility boundary. The existing full-source process scenario explicitly selects full-source mode so both execution paths retain coverage. Native queue execution, configured review and hosted cost/quality measurements remain pending.
