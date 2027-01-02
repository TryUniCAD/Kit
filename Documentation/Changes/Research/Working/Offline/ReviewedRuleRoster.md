# Freeze the reviewed reader rule roster

The [reviewed rule roster](../../../../../re/automation/InferenceGrid/Authoring/Independent/ReviewedRuleRoster.py) lists the read rules eligible for an automated reader change.
It accounts for every candidate in one knowledge-store snapshot.

## Use

Call `ReviewedRuleRoster.freeze(store_path, reader_root, reader_revision)` from the independent research automation.
Pass the existing knowledge-store directory, the reader checkout path, and the full Git commit SHA.
A missing store or an invalid revision argument raises `ValueError`.

| Result key | Content |
| --- | --- |
| `rules` | Eligible entries with `knowledge_sha256`, `rule_id`, `binding_sha256`, and `family` |
| `held` | Other candidates with `knowledge_sha256`, `rule_id`, `family`, and a `reason` |
| `sha256` | SHA-256 of the UTF-8 compact JSON object containing `rules` and `held`, with sorted object keys |

Both lists are ordered by rule ID and then knowledge SHA-256.
Each eligible rule must pass the existing blind lookup and match the requested checkout and revision.
The roster checks shared concrete conditions so overlapping lists cannot hide lookup ambiguity.
The replay binding must pass the existing reviewed read-binding check.

The roster records eligibility at freeze time.
Before applying a rule, check its current eligibility and binding digest again.
The result carries research eligibility only.
Reader changes and native acceptance require their own verification.

## Verification

A Windows Python 3.14 process smoke exercised the real store, gate history, and binding check.
It used temporary stores, a temporary Git checkout, and synthetic source-condition observations.
It checked an empty roster, one eligible rule, and diagnostic holds for eight ineligible candidates.
The holds covered pending, unvalidated, stale revision, wrong checkout, disclosed, unreviewed, superseded, and overlapping candidates.
Introducing the overlap also held the previously eligible rule.
Repeated freezes produced the same digest, and the overlap changed the digest.
