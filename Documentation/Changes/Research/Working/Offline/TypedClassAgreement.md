# Require typed ownership and a common schema for class decisions

Use the existing [offline decision worker](OfflineDecisionWorker.md) with
`identify_class`. The worker passes the admitted bytes, exact SOLIDWORKS
feature key's native ID and the original record span to the
[archive resolver](../ClassIdentityFromArchiveMap.md). It retains the full
span for this check because the following tag can be part of the provenance.
The ordinary diagnostic record still excludes that tag.

Each row retains `typed_identity`. If a tag lacks matching typed evidence,
the worker keeps the tag under `observed_tag` and clears the row's class
and schema. When individually identified rows disagree on schema, their
individual values remain visible. In either case the aggregate stays
`unresolved` and the scheduler receives `waiting_evidence`. Only consistent
rows from every usable source can supply a class and schema for recipe lookup.
An unavailable source still stops publication before lookup.

## Verification

Five isolated Windows scheduler wakes used the scheduler at `9d5e68fd35`
and the revised worker with SHA-256
`1e83d85294f9e884dd75c2b792e44b645563eed68a8654b26f03bda35585624d`.
The matching schema 7 pair resolved with one lookup. A 7 and 8 pair, an
unreached reference and a definition after failed setup each published an
unresolved decision with no lookup. A missing source produced no decision.
The exercise checked the attempt manifest, worker receipt, ledger and evidence
hashes. It used synthetic selection and ranking, an empty exposure store,
synthetic archive streams, model, header and body callbacks, and an inert
recipe lookup. The archive map, class resolver and scheduler ran in the
worker workflow.

The matching pair exercised a direct worker input. The ranker can already
identify this class when it has the same typed evidence. These checks do
not show that the selector emits such a job, recover any missing map index,
qualify an unseen case or establish native acceptance. Every gap stays open.
