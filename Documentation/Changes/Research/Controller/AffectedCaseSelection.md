# Select unresolved cases and reuse unchanged comparisons

## Behavior

Task `A03-AffectedCases` adds evidence-bound selection to the existing research controller.
It runs directly from main and does not inherit PR #1005.
Progressive qualification belongs to a separate delivery.

The index reads retained campaign plans, results, controller definitions, receipts and accepted native artifacts.
Each case records format, version, record category, feature mode, diagnostic and missing capability.
Missing observations remain unknown. Unknown fields admit a case conservatively.
Previously unsupported cases and failed decoders can therefore receive a new rule without prior successful rule usage.
Known format and mode mismatches exclude cases.

Rules supply an explicit applicability roster. Axes intersect within a rule; alternative values and separate rules form unions.
Each selection records rule identity, applicability digest, matched values and conservative unknowns.
Equivalent requests use stable controller job identities.
Repeated submissions retain attempts, completed results and exhausted states for the same revision.
A changed decoder revision receives a separate job with the original retry, timeout and resource limits.
Native captures and measurement reports remain dependencies, never new capture requests.

A rejected case parks that case. Unavailable or drifting cohort evidence parks that cohort.
Other cohorts and cases continue through normal controller leases and dependency handling.
No AI authorization, recovery policy or budget changes.

## Run selection

Use a clean committed checkout with the deployed decoder revision.
Keep the rules outside exchanged CAD files.

```json
[
  {
    "id": "bounded-angle-rule",
    "applicability": {
      "format": ["solidworks.sldprt"],
      "record_category": ["sketch_arc"],
      "feature_mode": ["end_condition=blind"],
      "missing_capability": ["angle"]
    }
  }
]
```

```sh
python re/automation/AffectedReplay/SelectCases.py /retained/Snapshot.json \
  --rules /work/Rules.json --output /work/Selection.json --submit
```

Omit `--submit` to inspect selections. Use an unused output path.
Exit 3 means some evidence or submissions parked; inspect the report and retain successful independent submissions.
Configure the existing supervisor with the matching checkout before running selected decoder jobs.
An affected decoder worker rejects a different deployed revision.

## Downstream reuse

After selection, supply the existing completed comparison roster as objects containing `store` and the controller's full `job` status.

```sh
python re/automation/AffectedReplay/CompareAffected.py /work/Selection.json \
  --comparisons /work/Comparisons.json --output /work/ComparisonRequests.json
```

Only comparisons consuming selected decoder jobs receive requests.
The worker validates current complete document bytes and tolerances before considering reuse.
It requires the same options, rule version, checking sources, Python runtime and accepted previous report.
Checking sources include interchange, history, BREP and the semantic comparison/session implementation.
Writer and unrelated research changes do not enter that checking identity.

A hit skips graph comparison and publishes a new report with fresh execution provenance and a previous-result digest.
Qualification remains unverified. Semantic relations, feature dependencies and expression dependencies remain part of the complete document identity.
Matching shape or scalar measurements alone cannot produce a hit.
Legacy reports without the new identity perform a fresh comparison.
Changed bytes, checking identity, options, rules or tolerances also perform a fresh comparison.
Invalid evidence is refused rather than silently reused.

## Verification and limits

The process fixtures are `Acceptance/AffectedReplay/VerifySelection.py` and `VerifyComparison.py` under `re/automation`.
Their integration wrappers participate in the existing complete-suite planner and merge-queue shards.
They use authored controller evidence and existing retained archive bytes, with no native application execution.
They do not qualify any new decoding rule or establish native CAD acceptance.

At `39e6069d9c328cb826934d5dba73c0ead4624b28`, both process measurements passed on macOS arm64 with Python 3.14.7.
The [measurement summary](../../../../re/automation/Acceptance/AffectedReplay/Measurements.json) retains source hashes, accepted result pins and observed timings.

Selection indexed five eligible cases and selected three: known unresolved, formerly unsupported and failed without a document.
A retained native rejection parked separately. Known category and mode mismatches excluded two cases.
The repeated request created no new jobs and left native captures at one attempt.
An exhausted selected decoder left its dependent waiting while another selected job remained claimable.
Indexing took 76.334 ms, rule matching took 0.060 ms, and indexing through submission took 138.555 ms.

Fresh and reused comparisons produced identical semantic reports after removing execution and reuse metadata.
Changes to dependency edges, relations and expression dependencies forced fresh evaluation.
Changed comparison budget and an obsolete checking identity also forced fresh evaluation.
The downstream CLI rebound an actual decoder artifact dependency, reused unchanged output and suppressed duplicate roster requests.
A separate invalid roster entry parked without stopping that request.

Fresh graph evaluation took 5.043 ms. Reused lookup took 0.226 ms and skipped one graph evaluation.
Checking identity cost 41.563 ms fresh and 42.542 ms reused, plus import-time checking and normal orchestration.
The complete first supervisor request took 3.756 seconds, including startup and its idle interval.
This tiny fixture demonstrates saved evaluation work, not a net speedup.
Single-run timings do not establish campaign throughput or native capture savings.
Remote CI, configured review and merge-queue acceptance remain outstanding.

Retained reports often lack version, category and capability labels.
Those unknowns broaden selection and reduce targeting precision.
The index rebuilds from retained evidence; it introduces no per-feature cache or partial decoding.
Full document byte equality can miss safe reuse when only nonsemantic metadata changes.
The semantic comparison observation does not replace independent source inventories or qualification boundaries.

The PR also carries the previously diagnosed planning-budget fixture repair because main does not contain it yet.
Both synthetic sides retain complete compact JSON and unchanged source/context limits.
Oversized-input rejection remains enabled. No reviewer budget or coverage policy changes.

## Resolved history repair

The newest occurrence of each campaign sample now owns its selection state.
A completed resolved case is retained in `index.resolved` with its accepted decoder provenance.
Older unresolved copies cannot re-enter selection. Rejected or invalid latest evidence parks its scope instead of reviving stale history.
The selection process fixture now appends a genuine completed read in a newer cohort and checks suppression of older unsupported history.

## Unreadable newer cohorts

A validated newest plan reserves its complete sample roster before result loading.
Missing, corrupt or mismatched results park those samples instead of reviving older outcomes.
If the plan itself cannot be validated, its affected roster is unknown.
The selector parks all older history conservatively; already validated newer independent cases continue.
This uncertainty boundary may reduce selection until the missing plan is restored.
Six process controls cover missing and corrupt plans/results, plan hash drift and result-to-plan mismatch, with a newer independent case.

## Accepted decoder outcome controls resolution

A campaign `read` label alone cannot resolve a case.
Accepted observations must cover every native input exactly once, report `read`, and contain no unresolved observations.
Contradictory, empty or duplicate observations keep the latest case selectable as unresolved, retaining the campaign label separately.
Five process controls cover unsupported, unresolved, read-with-gaps, empty and duplicate accepted observations beneath a campaign `read` label.
The original valid resolved case still suppresses its older history.

## Partial diagnostics and absent options

A diagnostic observed in one native input does not establish diagnostic completeness for other observations or unresolved entries.
The diagnostic axis retains unknown status whenever an observation or unresolved entry lacks both a reason and diagnostic.
Option selectors use `name=value`. Missing option names remain unknown even when recipe and campaign mode are recorded.
Recorded option mismatches still exclude cases. Selection explanations identify the missing requested option.
Six additional real ledger/CLI controls cover partial diagnostics, unknown unresolved entries, absent or unrelated options, and known diagnostic/option mismatches.
Repeated requests preserve existing jobs and native capture attempts.
