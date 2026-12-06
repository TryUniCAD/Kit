# Disposable clone maintenance can outlive its commit

Expected: waiting for the fixture commit process also finishes every Git write before confined checkout teardown.

Observed: [candidate Linux shard 15](https://github.com/TryUniCAD/Kit/actions/runs/47717763236/job/146298479204) passed its admission assertions but failed teardown with a nonempty `.git/objects/info/commit-graphs` directory. The fixture and cleanup were unchanged from accepted main. The failed runner did not record the writer process identity.

Git commands can launch detached automatic maintenance after writing data; the [Git maintenance documentation](https://git-scm.com/docs/git-maintenance) specifies this default and its commit-graph task. A real foreground positive control under forced host settings launched both maintenance and commit-graph writing. The repaired actual fixture under the same settings launched neither and completed its refusal and teardown checks.

Set `maintenance.auto=false` and `gc.auto=0` through [clone-local configuration](https://git-scm.com/docs/git-clone) when constructing the disposable repository. These settings apply before history hydration and remain local to the fixture. Preserve clean-source identity checks, clone cleanup confinement and failure propagation. Do not ignore teardown errors, widen deletion scope or alter host/global Git policy. The [repair receipt](../../../re/automation/Acceptance/CatalogueBuilderIntegration/FusionTeardownRepair.json) retains controls and execution limits.
