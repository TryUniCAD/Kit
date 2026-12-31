# Hold a failed staged generation for correction

This option applies only to the synthetic workspace in [Deploy and recover a staged generation](DeployStagedGeneration.md).
It does not configure a live installation.

Add `--failure-policy fix-forward` to a pinned `deploy` command.
The command saves the selection under exclusive custody in `Deploy/FailurePolicy.json`.
A workspace without a selection uses automatic rollback.
Later deployments inherit the selection. After successful correction, a new deployment can select `--failure-policy rollback`.
Neither recovery nor source backup accepts a policy override.

When a start fails, the deployer records the fault, failed pointer digest, predecessor and observation time.
It stops the supervisor and returns `held` with exit 3. It keeps the active pointer on the failure.
Inspect the fault and launch log. Select a different corrected generation in the pinned catalog.
Use the active digest from the hold as `--expected-active`. The usual stage, evidence, budget and custody checks still apply.
A hold excludes attempts to select a failed generation, a predecessor of a failed generation or rollback mode.
A generation that failed in this mode remains excluded after correction.

Run `recover` after interruption. Recovery repairs missing runtime records before reporting the hold.
Before pointer publication it keeps the failed generation stopped.
After publication it can start the journaled correction whose predecessor digest matches the hold.
A failed correction creates another hold and retains earlier failure evidence.
Only a successful start under the existing health criteria clears the hold.

Keep the [policy record and deployment journal](../../../../Gotchas/Research/Supervisor/Rollout/FailurePolicyLoss.md) together.
The standalone pointer promoter does not perform deployment or correct a hold.
The option covers failures detected by deployment and recovery. It does not change the supervisor's retry rules for individual workers.

## Verification

On 2026-12-31 the private patch against `d312cb8ba4` passed 44 commands in six synthetic process scenarios.
Run `CheckGapDeploy.py` with the usual source pins and add `--only fixforward --only interruptedhold --only crash --only forward --only race --only restartdata`.
These checks cover interrupted holds and corrections, a second failure, missing and stale records, operator stops, concurrent custody, default rollback, exposure preservation, charge recovery and restart data.
All six supervisors stopped at teardown. No native application, real input or paid model was used.

For the optional current report check, see [Verify the reporter after recovery](VerifyRecoveredReporter.md).
