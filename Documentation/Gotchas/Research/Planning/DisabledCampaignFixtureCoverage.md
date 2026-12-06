# Disabled campaign fixtures must cover every independent catalogue alias

Expected: omitting automatic builder development prepares the complete requested catalogue without creating builder jobs, spending model budget or executing attempts.

Observed: [PR #530 candidate Windows shard 8](https://github.com/TryUniCAD/Kit/actions/runs/47672673511/job/146155739340) successfully prepared 24 entries, but the disabled-mode process fixture still required the earlier count of 17. Seven newly registered qualification builders expanded the independently authored fixture. Its 26 aliases form 24 entries because rectangle/dimension and circle/dimension each share one legacy recipe.

Workaround: compare exact alias groups against the independent test recipe roster and explicit legacy/unsupported groups. Assert no missing, extra or duplicate groups, preserve unsupported surface states, and require empty attempts, no native verification, no builder job and no model-budget file. Do not derive expected coverage from the production registry or remove the disabled-mode integration check.

The same stale cardinality also remained in the written-campaign repeatability fixture, observed on Linux shard 10 and Windows shard 6 of [candidate run 47674684438](https://github.com/TryUniCAD/Kit/actions/runs/47674684438). Audit every consumer of the expanded independent fixture. Compare exact recipe identities as well as alias groups; preserve written-spec equality, duplicate detection, next-recipe fingerprints and stable repeated preparation.
