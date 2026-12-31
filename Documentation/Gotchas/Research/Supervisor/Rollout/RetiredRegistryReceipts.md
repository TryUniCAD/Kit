# A missing registry receipt can have moved

A receipt can disappear from its active path when the registry retires a capture. Restoring it from a previous snapshot would make retired work current again. RegistryQualification.Retire moves the receipt under the recipe's Retired directory. It also moves the corresponding result and names it after the result folder.

Match the recipe, retired filename and digest before accepting a move. Hold recovery when the same retired name has different bytes and no exact match. An unrelated recipe can have an identical receipt. Its digest alone cannot prove retirement.

The [restart rehearsal](../../../../Changes/Research/Supervisor/Rollout/RestoreRestartData.md) moves a synthetic receipt before recovery and checks that the active path stays absent.
