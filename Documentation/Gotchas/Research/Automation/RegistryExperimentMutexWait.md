# A registry request can change during the desktop mutex wait

## Expectation

A request that the experiment queue withdraws before desktop admission starts no new native work.

## Observed behavior

The owner used to read the queue before charge. The desktop oracle then waited for the mutex.
A private process smoke withdrew a synthetic request during that wait and reached the stand-in launch.

## Resolution

Use an owner revision with the [guarded request check](../../../Changes/Research/Capture/SolidWorks/OwnerAdmission/RegistryExperimentAdmission.md).
Inspect `OracleAdmission.json` for `not_admitted` and the hold reason. When the queue has
moved the request to `Stale`, its withdrawn report shows how many earlier charges remain.
